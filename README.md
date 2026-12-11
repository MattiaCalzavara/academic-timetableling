# Timetabling accademico

**Esperimenti di Programmazione Lineare Intera per il Timetabling Accademico**  
Tesi di laurea triennale di Mattia Calzavara, Ingegneria Informatica, Università degli Studi di Padova. Relatore Prof. Domenico Salvagnin, A.A. 2024–2025.

[Leggi la tesi completa (PDF, 46 pagine)](docs/tesi.pdf)

Il modello assegna sezioni, gruppi e aule a fasce orarie settimanali. I vincoli rigidi regolano capienze e conflitti tra lezioni. SCIP minimizza le penalità associate alle preferenze dei docenti, alle richieste d’aula e alla distribuzione delle lezioni su più giorni.

## Risultati della tesi

Su 49 istanze, SCIP ha dimostrato l’ottimalità per 38 e l’inammissibilità per 7. Le altre 4 hanno raggiunto il limite di un’ora. Il capitolo 5 descrive gli esperimenti e il significato delle colonne. Sono disponibili i risultati aggregati per istanza e un piccolo esempio sintetico eseguibile. Per ripetere l’intero benchmark occorrono i file di input originali. [Tabella dei risultati](Tesi/Capitoli/excell/tab3.csv)

## Eseguire il modello

Dalla radice del progetto, con Python 3.12 su macOS o Linux:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python timetabling/main.py examples/minima.ectt
```

Su Windows si può creare l’ambiente con `py -3.12 -m venv .venv` e usare `.venv\Scripts\python.exe` al posto di `python` negli ultimi due comandi. Gli esperimenti della tesi usavano Python 3.9.1 e PySCIPOpt 5.4.1.

L’esempio comprende due corsi con lo stesso docente, due aule e un curriculum. Il valore ottimo atteso è **0**, cioè tutte le preferenze possono essere soddisfatte. Passando una cartella al posto del file, il programma risolve in sequenza le istanze `.ectt` che contiene. Scrive il riepilogo in `model_log.txt` e il log del solver in `scip.log` nella directory di lavoro. Per la visualizzazione desktop opzionale, installare `pandas` e `pandasgui` e aggiungere `--visualizza`.

## Materiali

| Percorso | Contenuto |
| --- | --- |
| [timetabling/](timetabling/) | Implementazione Python e parametri del modello in `Global_var.py` |
| [examples/minima.ectt](examples/minima.ectt) | Istanza dimostrativa |
| [Tesi/](Tesi/) | Sorgenti LaTeX, bibliografia, figure e tabelle sperimentali |
| [docs/](docs/) | Pagina statica del progetto e PDF compilato |
| [timetabling.zip](timetabling.zip) | Archivio storico del codice usato per la tesi |

## Ricompilare la tesi

Servono Make, una distribuzione TeX completa con XeLaTeX, latexmk e Biber, e il font Times New Roman. Dalla radice eseguire `make tesi`. I file intermedi finiscono in `Tesi/build/` e il PDF aggiornato in `docs/tesi.pdf`.

## GitHub Pages

Per l’anteprima locale aprire [docs/index.html](docs/index.html) nel browser. Quando i file saranno sul branch `main`, in **Settings → Pages → Build and deployment** selezionare **Deploy from a branch**, scegliere **main** e **/docs**, quindi salvare. La pagina e il PDF vengono serviti direttamente dalla cartella. [Guida di GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

Il codice è distribuito con [licenza MIT](LICENSE).
