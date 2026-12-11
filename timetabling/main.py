import argparse
from datetime import datetime
from pathlib import Path

from pyscipopt import Model, quicksum
from Professor import Professor
from Course import Course
from Group import Group
from Section import Section
from Room import Room
import Global_var as gv


def buildmodel():
    # Model
    model = Model()


    model.hideOutput(True)  # silentMode

    # -----------------------------------------------
    #          VARIABLES
    # -----------------------------------------------
    #4.2.1.1
    #z_sdtr se section è programmata in giorno d, ora t, stanza r
    z = {}
    for s in S:
        for d in D:
            for t in T:
                for r in R:
                    z[(s, d, t, r)] = model.addVar(vtype='B', name="z[(%s,%s,%s,%s)]" % (s, d, t, r))
    #4.2.1.2
    #w_pdt se il professore p è programmato in giorno d, ora t
    w = {}
    for p in P:
        for d in D:
            for t in T:
                w[(p, d, t)] = model.addVar(vtype='B', name="w[(%s,%s,%s)]" % (p, d, t))
    #4.2.1.3
    #x_gs se il gruppo g  segue in sezione s
    x = {}
    for g in G:
        for s in S:
            x[(g, s)] = model.addVar(vtype='B', name="x[(%s,%s)]" % (g, s))
    #4.2.1.4
    #u_gdts se il gruppo g è programmato in giorno d, ora t, sezione s
    u = {}
    for g in G:
        for d in D:
            for t in T:
                for s in S:
                    u[(g, d, t, s)] = model.addVar(vtype='B', name="u[(%s,%s,%s,%s)]" % (g, d, t, s))
    #4.2.1.5
    #per vincolo spread
    day_used = {}
    for s in S:
        for d in D:
            day_used[s, d] = model.addVar(vtype='B', name="day_used[(%s,%s)]" % (s, d))
    # -----------------------------------------------
    #          Auxiliary Variables
    # -----------------------------------------------

    #4.2.2.1
    t0 = {}
    for p in P:
        for d in D:
            for t in T:

                if (p.avail(d, t) <= 0):
                    t0[(p, d, t)] = model.addVar(vtype='B', name="t0[(%s,%s,%s)]" % (p, d, t))
    #4.2.2.2
    t4 = {}
    for p in P:
        for d in D:
            t4[(p, d)] = model.addVar(vtype='B', name="t4[(%s,%s)]" % (p, d))

    #4.2.2.3
    #variabile per lezioni nella stanza,
    #1 se non è rispettata la richiesta della stanza, 0 altrimenti in giorno e ora D T
    t1 = {}
    for s in S:
        if s.room_constraint() is not None:
            for d in D:
                for t in T:

                        t1[(s, d, t)] = model.addVar(vtype='B', name="t1[(%s,%s,%s)]" % (s, d, t))

    #4.2.2.4
    #variabile per vincolo giorni sparsi
    violates_days = {}
    for s in S:
        violates_days[s] = model.addVar(vtype='B', name="violates_days[%s]" % (s))

    # -----------------------------------------------
    #          HARD CONSTRAINTS
    # -----------------------------------------------

    #4.3.1.1

    #Each section s must be scheduled for exactly periods(s) time slots per week
    for s in S:
        model.addCons( quicksum(z[(s, d, t, r)] for d in D for t in T for r in R if (s, d, t, r) in Y) ==int(s.periods()))

    #4.3.1.2

    #For each d ∈ D, t ∈ T, r ∈ R at most one section s can be assigned (one class at a time in each room)
    for d in D:
        for t in T:
            for r in R:
                model.addCons(
                    quicksum(z[(s, d, t, r)] for s in S if (s, d, t, r) in Y) <= 1
                )

    #4.3.1.3

    #Each section that has mandated times must be scheduled accordingly
    #solo fatto quello con giorno e ora definito
    for s in S:
        for do in D:
            for to in T:
                if (do, to) in s.mandate():
                        #print (i+1,"aggiunto vincolo per sezione " + str(s) + " giorno " + str(do) + " ora " + str(to))
                        model.addCons(
                            quicksum(z[(s, do, to, r)] for r in R if (s, do, to, r) in Y) == 1
                        )

    #For each p ∈ P the set of sections s with prof(s) = p must be scheduled at disjoint times (no collisions allowed), and they must all be scheduled
    #4.3.1.4
    for p in P:
        for d in D:
            for t in T:
                model.addCons(
                    quicksum(z[(s, d, t, r)] for s in S for r in R if ((s, d, t, r) in Y and s.prof()==p.name())) == w[(p, d, t)]
                )

    #4.3.1.5

    #For each group g ∈ G, and each c ∈ Cg, group g must be scheduled for exactly one section that teaches course c
    #ogni gruppo frequenta i canali dei corsi del curriculum

    for g in G:
        for c in g.get_courses():
            model.addCons(
                quicksum(x[(g, s)] for s in S if s.pi() == c) == 1
            )

    #4.3.1.6

    #For each g ∈ G, the set of sections that g is enrolled in, must be scheduled at disjoint times (no collisions).
    
    for (g,s) in W:
         model.addCons(
             quicksum(u[(g,d,t,s)] for d in D for t in T) == s.periods()*x[(g,s)]
         )
    #4.3.1.7
    #If group g is enrolled in section s then reserve the periods that s meets for the timetable of g
    for g in G:
        for s in S:
            for d in D:
                for t in T:
                    if((g,s) in W):
                        model.addCons(
                            quicksum(z[(s,d,t,r)] for r in R if (s,d,t,r) in Y) <= u[(g,d,t,s)] +(1-x[(g,s)])
                        )
    #4.3.1.8
    #Each group should be enrolled the correct total number of periods that the group requires

    for g in G:
        model.addCons(
            quicksum(u[(g,d,t,s)] for d in D for t in T for s in S if (g,s) in W) == quicksum(c.periods() for c in g.get_courses())
        )
    #4.3.1.9
    #Each group should only have one section at a time

    for g in G:
        for d in D:
            for t in T:
                model.addCons(
                    quicksum(u[(g,d,t,s)] for s in S if (g,s) in W) <= 1
                )

    #4.3.1.10
    #For each section s, the number of students enrolled should not exceed cap(s)
    #HARD CONSTRAINT

    for s in S:
        model.addCons(
            quicksum((x[(g,s)]*g.size()) for g in G if (g,s) in W) <= s.cap()# + ts[s]
        )
    #4.3.1.11
    #Una sezione s in un dato giorno d e ora t può essere in al massimo una stanza r
    for s in S:
        for d in D:
            for t in T:
                model.addCons(
                    quicksum(z[s, d, t, r] for r in R if (s, d, t, r) in Y) <= 1, name = "room_constraint"
                )
    #  Vincoli di Collegamento: z -> day_used
    #4.3.1.12
    for s in S:
        for d in D:
            # Se una qualsiasi z è 1, allora day_used deve essere 1
            # sum(z) <= M * day_used
            model.addCons(
                quicksum(z[s, d, t, r]  for t in T for r in R if (s,d,t,r) in Y) <= gv.BigM* day_used[s, d]
            )
            # Se day_used[c,d] è 1, allora almeno una z[s,d,t,r] deve essere 1
            # day_used <= sum(z)  (Questo è più stretto e spesso preferibile a z[s,d,t,r] <= day_used per ogni s,t,r)
            model.addCons(
                day_used[s, d] <= quicksum(z[s, d, t, r]  for t in T for r in R if (s,d,t,r) in Y)
            )




    #-----------------------------------------------
    #          SOFT CONSTRAINTS
    #-----------------------------------------------

    #4.3.2.1
    #For each p ∈ P, if avail(p)dt ≤ 0, then do not schedule any section with prof(s) = p, or coprof i (s) = p, at time and day (d, t).

    for p in P:
        for d in D:
            for t in T:
                if (p.avail(d, t) <= 0):

                    model.addCons(
                        w[(p, d, t)] <= t0[(p, d, t)]
                    )

    #4.3.2.2
    #On any given day, a professor should not teach both first period and last period

    for p in P:
        for d in D:
            model.addCons(
                w[(p,d,T[0])] + w[(p,d,T[-1])] <= 1+ t4[(p,d)]
            )


    #4.3.2.3
    #le lezioni devono cercarsi di tenersi nella stanza richiesta
    #For each section, if roomconstraint(s) == null, schedule normally, otherwise schedule for respect the constraint.
    for s in S:
        if s.room_constraint() is not None:
            for d in D:
                for t in T:
                    room_s = s.room_constraint()

                    model.addCons(t1[(s, d, t)] == quicksum(z[(s, d, t, r)] for r in R if r != room_s))

    #4.3.2.4
    #For each course course try to respect spread days

    for s in S:
        # Se la somma dei giorni usati è >= 3 spread_in  la violazione DEVE essere 0.
        model.addCons(
            s.pi().spread_in() - quicksum(day_used[s, d] for d in D) <= gv.BigM * violates_days[s],
        )\



    # -----------------------------------------------
    #              OBJECTIVE FUNCTION
    # -----------------------------------------------
    #al momento aggiunte solo 1 sum , 2 sum,
    #nella prima sommatoria c e costante generale elevata alla priorità, nel modello la personale per ogni prof
    #terza sommatoria constr 4.6
    # quarta sommatoria constr 4.7
    # condizione per capacità soft gv.cs*quicksum(ts[s] for s in S)  +
    model.setObjective(quicksum(gv.c*(-p.avail(d, t))*t0[(p,d,t)] for p in P for d in D for t in T if p.avail(d, t) <= 0) + gv.d4*quicksum(t4[(p,d)] for p in P for d in D)+   gv.c_room*quicksum(t1[(s, d, t)] for s in S if s.room_constraint() is not None for d in D for t in T) + gv.c_spread*quicksum(violates_days[s] for s in S), sense="minimize")


    model.data = z, w, x, u, t4, t0
    return model

if __name__ == '__main__':

    parser = argparse.ArgumentParser(description="Genera orari accademici con SCIP.")
    parser.add_argument("input", type=Path, help="File .ectt o cartella di istanze")
    parser.add_argument("--visualizza", action="store_true", help="Apri le tabelle con PandasGUI")
    args = parser.parse_args()
    visual_dati = args.visualizza
    if visual_dati:
        import pandas as pd
        from pandasgui import show

    if args.input.is_dir():
        instances = sorted(path for path in args.input.glob("*.ectt") if path.is_file())
    elif args.input.is_file() and args.input.suffix == ".ectt":
        instances = [args.input]
    else:
        parser.error("Indicare un file .ectt esistente o una cartella di istanze.")
    if not instances:
        parser.error("La cartella non contiene file .ectt.")

    for file_path in instances:
        namefile = file_path.name
        content = file_path.read_text(encoding="utf-8-sig")

        # impostazioni lav_d e lav_h
        lines = content.strip().split('\n')
        n_corsi= int([line.split(': ')[1] for line in lines if line.startswith('Courses')][0])
        n_stanze= int([line.split(': ')[1] for line in lines if line.startswith('Rooms')][0])
        gv.Lav_d = int([line.split(': ')[1] for line in lines if line.startswith('Days')][0])
        gv.Lav_h = int([line.split(': ')[1] for line in lines if line.startswith('Periods_per_day')][0])
        n_curricula= int([line.split(': ')[1] for line in lines if line.startswith('Curricula')][0])
        n_pref= int([line.split(': ')[1] for line in lines if line.startswith('UnavailabilityConstraints')][0])
        n_roomConst= int([line.split(': ')[1] for line in lines if line.startswith('RoomConstraints')][0])
        # giorni
        D = []
        for i in range(0, gv.Lav_d):
            D.append(i)

        # ore lavorative
        T = []
        for i in range(0, gv.Lav_h):
            T.append(i)

        # professori
        professors_by_name = {}
        P = professors_by_name.values()

        # corsi
        C = set()


        def find_course_by_id(course_id: str) -> Course:
            for course in C:
                if course.get_name() == course_id:
                    return course
            raise ValueError(f"Course with ID {course_id} not found.")


        # sezioni/ canale per corso
        S = set()

        start_index = lines.index('COURSES:') + 1
        end_index = start_index
        while end_index < len(lines) and lines[end_index].strip():
            end_index += 1

        # inserimento corsi, professori e sezioni
        course_lines = lines[start_index:end_index]
        i = 0
        for line in course_lines:
            words = line.split()

            c_id = words[0]
            prof = words[1]
            tot_hours = int(words[2])
            spread = int(words[3])
            cap = int(words[4])
            stab = words[5]
            if prof not in professors_by_name:
                professors_by_name[prof] = Professor(prof)
            pr = professors_by_name[prof]
            cours = Course(c_id, tot_hours, spread)
            C.add(cours)
            S.add(Section(i, pr, cours, False, cap))
            i += 1

        # Rooms
        R = set()
        start_index = lines.index('ROOMS:') + 1
        end_index = start_index
        while end_index < len(lines) and lines[end_index].strip():
            end_index += 1

        room_lines = lines[start_index:end_index]
        for line in room_lines:
            words = line.split()
            r_id = words[0]
            r_cap = int(words[1])
            # nei dati non hanno senso
            # r_type=words[2]

            R.add(Room(r_id, r_cap))

        # Gruppi
        G = set()
        start_index = lines.index('CURRICULA:') + 1
        end_index = start_index
        while end_index < len(lines) and lines[end_index].strip():
            end_index += 1

        curriculum_lines = lines[start_index:end_index]
        for line in curriculum_lines:
            words = line.split()
            g_id = words[0]
            # g_ncourse=int(words[1])
            group = Group(g_id)
            G.add(group)

            # Calcola la dimensione minima tra le capacità dei corsi del curriculum
            #nei dataset non sono presenti dimensione dei gruppi, quindi la fisso al minimo della capacità dei corsi nei curricula
            min_capacity = float('inf')

            for k in range(0, int(words[1])): #words[1] è il numero di corsi
                corso=find_course_by_id(words[k + 2])
                group.add_course(corso)

                # Trova la sezione corrispondente al corso e calcola la capacità
                #min_capacity = min(min_capacity, next((s.cap() for s in S if s.pi() == corso)))

            # Imposta la dimensione del gruppo al minimo calcolato
            #print ("min_capacity", min_capacity)
            #group.set_size(min_capacity)
        #for g in G :
            #print(g.size())

        # inserimento constraint prof

        start_index = lines.index('UNAVAILABILITY_CONSTRAINTS:') + 1
        end_index = start_index
        while end_index < len(lines) and lines[end_index].strip():
            end_index += 1

        prof_preferences = lines[start_index:end_index]
        for line in prof_preferences:
            words = line.split()
            c_name = words[0]
            day = int(words[1])
            time = int(words[2])
            # Cerca la prima sezione (Section) nell'insieme S il cui corso (pi()) ha un nome corrispondente a c_name.
            # Se trova una corrispondenza, assegna quella sezione alla variabile sect. Se non trova nulla, assegna None

            """
            vincolo hard che non usiamo
            sections = [s for s in S if s.pi().get_name() == c_name]
            for sect in sections:
                print(sect,sect.pi(), day, time)
                sect.set_availability(day, time)
            """
            #  constraint professore (soft)

            sect = next((s for s in S if s.pi().get_name() == c_name), None)
            sect.get_Oprof().set_availability(day, time, -2)

        # inserimento constraint corsi stanze
        start_index = lines.index('ROOM_CONSTRAINTS:') + 1
        end_index = start_index
        while end_index < len(lines) and lines[end_index].strip():
            end_index += 1

        room_constraint = lines[start_index:end_index]
        for line in room_constraint:
            words = line.split()
            c_name = words[0]
            r_name = words[1]

            room = next((r for r in R if r.number() == r_name), None)
            course = next((c for c in C if c.get_name() == c_name), None)
            if room and course:

                course.set_room_constraint(room)

            else:
                raise ValueError(f"Room or course not found for {c_name} and {r_name}")

        # stanze appropriate
        # Y = {s ∈ S, d ∈ D, t ∈ T, r ∈ R : roomtype(s) = type(r), cap(s) ≤ cap(r), }
        Y = set()
        for s in S:
            for d in D:
                for t in T:
                    for r in R:

                        if s.cap() <= r.cap() and s.type() == r.type():
                            Y.add((s, d, t, r))

        # aggiunge una coppia solo se la sezione insegna un corso contenuto nel curriculum di g
        W = {(g, s) for g in G for s in S if s.pi() in g.get_courses()}


        #-----------------------------------------------
        #              Lancia il modello
        #-----------------------------------------------

        print ("Creazione del modello...")
        model = buildmodel()
        with open("scip.log", "a") as log:
            log.write("========================================\n")
            log.write("Model: " + namefile + "\n")

        model.setLogfile("scip.log")  # Imposta il file di log
        model.setParam("display/verblevel", 5)

        model.setParam("limits/time", 3600)  # Imposta un limite di tempo di 1 ora

        print("Inizio ottimizzazione...")
        model.optimize()
        #model.writeProblem("debug_model.lp")
        status = model.getStatus()
        with open("scip.log", "a") as log:
            log.write("Status: " + str(status) + "\n")
            log.write("========================================\n")
        log_file = "model_log.txt"
        with open(log_file, "a") as log:

            log.write(
                f"Dataset: {namefile}  | Date: {datetime.now().strftime('%Y-%m-%d')} | Time: {datetime.now().strftime('%H:%M:%S')}\n")
            log.write(f"N_corsi: {n_corsi} | N_stanze: {n_stanze} | N_prof: {len(P)} | N_sezioni: {len(S)} | N_gruppi: {len(G)}\n")
            log.write(f"Giorni: {gv.Lav_d} | Ore: {gv.Lav_h} | N_curricula: {n_curricula} | N_pref: {n_pref} | N_roomConst: {n_roomConst}\n")
            log.write(f"solving time: {int(model.getSolvingTime() // 3600)}h {int((model.getSolvingTime() % 3600) // 60)}m {int(model.getSolvingTime() % 60)}s\n")
            log.write(f"Gap: {model.getGap()}\n")
            log.write(f"Nodes: {model.getNNodes()}\n")

            log.write(f"Number of solutions found: {model.getNSolsFound()}\n")
            if model.getNSols() > 0:
                log.write(f"Solution value: {model.getObjVal()}\n")
            else:
                log.write("No feasible solution found.\n")
                if status == 'infeasible':
                    log.write("Model is infeasible.\n")
            log.write("----------------------------------------\n")
        print ("Dataset: " + namefile)
        print("solving time",model.getSolvingTime())
        print("Gap",model.getGap())
        print("Nodes",model.getNNodes())
        print("Number of solutions found: ", model.getNSolsFound())
        if model.getNSols() > 0:
            print("valore Soluzione: ", model.getObjVal())
        else:
            print("No feasible solution found.")
            continue

        z, w, x, u, t4, t0 = model.data
        """
        #-----------------------------------------------
        #              VISUALIZZAZIONE DATI COMPLESSIVI DEBUG
        #-----------------------------------------------
    
        
    
        # visualizziamo se il gruppo g è segue in sezione s
    
        # Popoliamo i dati con le variabili x[(g, s)] per ogni combinazione di g e s
        data_Xgs =[]
        for g in G:
            row = [f"{g}"]  # Inizio della riga con il gruppo (g)
    
            for s in S:
                # Aggiungi il valore della variabile x per quella combinazione di g e s
                value = model.getVal(x[(g, s)])  # Estrae il valore della variabile x[(g, s)]
                row.append(f" {'si' if int(value) == 1 else 'no'}")  # Aggiungi alla riga il valore della variabile
    
            data_Xgs.append(row)
    
        # Creazione di un DataFrame
        df_Xgs = pd.DataFrame(data_Xgs, columns=["Gruppo"] + [f"Sezione {s}" for s in S]).set_index("Gruppo")
    
        #visualizziamo w_pdt se il professore p è programmato in giorno d, ora t
    
        data_Wpdt = []
    
        for p in P:
            row = [f"{p}"]
    
            for d in D:
                for t in T:
                    value = model.getVal(w[(p, d, t)])
                    row.append(f" {'si' if int(value) == 1 else 'no'}")
    
            data_Wpdt.append(row)
    
        df_Wpdt = pd.DataFrame(data_Wpdt, columns=["Professore"] + [f"Giorno {d}, Ora {t}" for d in D for t in T]).set_index("Professore")
    
        #visualizziamo z_sdtr se section è programmata in giorno d, ora t, stanza r
        lista_Zsdtr = []
        for s in S:
            data_Zsdtr = []
            for r in R:
                row = [f"{s} in {r}"]
                for d in D:
                    for t in T:
                        value = model.getVal(z[(s, d, t, r)])
                        row.append(f"{'SI'if int(value) == 1 else 'no'}")
                data_Zsdtr.append(row)
    
            df_Zsdtr = pd.DataFrame(data_Zsdtr, columns=["sezione in stanza"] + [f"Giorno {d}, Ora {t}" for d in D for t in T]).set_index("sezione in stanza")
            lista_Zsdtr.append(df_Zsdtr)
    
        # Visualizzazione u_gdts se il gruppo g è programmato in giorno d, ora t, sezione s
    
        lista_Ugdts = []
        for g in G:
            data_Ugdts = []
            for s in S:
                row = [f"{g} in {s}"]
                for d in D:
                    for t in T:
                        value = model.getVal(u[(g, d, t, s)])
                        row.append(f"{'si' if int(value) == 1 else 'no'}")
                data_Ugdts.append(row)
    
            df_Ugdts = pd.DataFrame(data_Ugdts, columns=["Gruppo in Sezione"] + [f"Giorno {d}, Ora {t}" for d in D for t in T]).set_index("Gruppo in Sezione")
            lista_Ugdts.append(df_Ugdts)
    
        show(df_Xgs, df_Wpdt, *lista_Zsdtr, *lista_Ugdts)
        """
        if(visual_dati):
            #-----------------------------------------------
            #              VISUALIZZAZIONE DATI SENSATI
            #-----------------------------------------------

            # per ogni gruppo che lezione e quando ce l'hanno

            #per ogni prof quando e in che aula ha lezione
            Room_Prof = []

            for p in P:
                row = [f"{p} "]
                #row1 = [f"{p} "]
                for d in D:
                    for t in T:
                        if model.getVal(w[(p, d, t)]) == 1:
                            for r in R:
                                for s in S:
                                    if s.prof() == p.name() and model.getVal(z[(s, d, t, r)]) == 1:
                                        #row1.append(f"G{d}T{t} ")
                                        row.append(f" {r}|S{s} ")
                        else:
                            row.append(" ")
                Room_Prof.append(row)
                #with open("Room_Prof.txt", "a") as file:
                    #file.write("".join(row1) + "\n")
                    #file.write("".join(row) + "\n")

            df_Room_Prof = pd.DataFrame(Room_Prof, columns=["Professore in Aula"] + [f"G {d}, h {t}" for d in D for t in T]).set_index("Professore in Aula")



            #per ogni gruppo per orario indicare stanza lezione section(canale)
            Group_Schedule = []
            for g in G:
                row = [f"{g}"]
                i=0
                for d in D:
                    for t in T:
                        trovato=False
                        for s in S:
                            if model.getVal(u[(g, d, t, s)]) == 1:
                                for r in R:
                                    if  model.getVal(z[(s, d, t, r)]) == 1:
                                        trovato=True
                                        row.append(f" R-{r.number()}  | S-{s.id()} ")
                        if(not trovato):
                            row.append(" ")


                Group_Schedule.append(row)
            df_Group_Schedule = pd.DataFrame(Group_Schedule, columns=["Gruppo"] + [f"G {d}, h {t}" for d in D for t in T]).set_index("Gruppo")
            #per ogni stanza indicare per ogni giorno e ora che gruppo ha lezione con il corso e prof

            Room_Schedule = []
            for r in R:
                row = [f"{r} "]
                for d in D:
                    for t in T:
                        trovato=False

                        for s in S:
                            #possono esserci più gruppi per sezione
                            strGroup=""
                            for g in G:

                                if (s, d, t, r) in Y and model.getVal(z[(s, d, t, r)]) == 1 and model.getVal(u[(g, d, t, s)]) == 1 :
                                    trovato=True
                                    strGroup+=f" G-{g} "

                            if(strGroup!=""):
                                row.append(f" {strGroup} | S-{s} | P-{s.prof()} ")

                        if(not trovato):
                            row.append(" ")

                Room_Schedule.append(row)

            df_Room_Schedule = pd.DataFrame(Room_Schedule, columns=["Stanza"] + [f"G {d}, h {t}" for d in D for t in T]).set_index("Stanza")

            #per ogni corso stampare ad ogni giorno ed ora con che prof e in che stanza
            Course_Schedule = []
            for c in C:
                row = [f"{c} "]
                for d in D:
                    for t in T:
                        trovato=False
                        for s in S:
                            for r in R:
                                if s.pi() == c and model.getVal(z[(s, d, t, r)]) == 1:
                                    trovato=True
                                    row.append(f" {s.prof()} | {r.number()} ")

                        if(not trovato):
                            row.append(" ")

                Course_Schedule.append(row)

            df_Course_Schedule = pd.DataFrame(Course_Schedule, columns=["Corso"] + [f"G {d}, h {t}" for d in D for t in T]).set_index("Corso")

            # per ogni corso stampare ad ogni giorno ed ora  e in che stanza
            Section_Schedule = []
            for s in S:
                row = [f"{s} "]
                for d in D:
                    for t in T:
                        trovato=False
                        for r in R:
                            if model.getVal(z[(s, d, t, r)]) == 1:
                                trovato=True
                                row.append(f" {r.number()} | {s.pi()}")
                        if(not trovato):
                            row.append(" ")

                Section_Schedule.append(row)
            df_Section_Schedule = pd.DataFrame(Section_Schedule, columns=["Sezione"] + [f"G {d}, h {t}" for d in D for t in T]).set_index("Sezione")

            show(df_Room_Prof,df_Group_Schedule,df_Room_Schedule,df_Course_Schedule,df_Section_Schedule)
