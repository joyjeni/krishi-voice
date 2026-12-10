# Run it

Three ways to start Krishi Voice. Pick one. None of them needs a key, an account for the app, or a `.env` file.

| Way | Needs on the computer | Good for |
|---|---|---|
| A. Python | Python 3.9 or newer, already installed | The quickest start on your own computer |
| B. Docker | Docker Desktop or Docker Engine | The exact command the judges run |
| C. GitHub Codespaces | Only a browser and a GitHub account | A computer you must not install or download anything on |

What was tried: all three, on 30 November 2026. Ways A and B were run inside a GitHub codespace, which is
way C; B built on the real `python:3.12-slim` image.

## A. On your own computer, with Python

1. Get the folder: download the repository as a zip and unzip it, or `git clone` it.
2. Open a terminal in the folder (the one that holds `app.py`).
3. Check Python, then start the app:

   | System | Check | Start |
   |---|---|---|
   | Mac | `python3 --version` | `python3 app.py` |
   | Windows | `py --version` | `py app.py` |
   | Linux | `python3 --version` | `python3 app.py` |

   If the check does not print a version of 3.9 or newer, Python is not installed. On a Mac the system then
   offers to install "command line developer tools", and on Windows it opens the Microsoft Store. That is an
   install: say no if this computer should stay as it is, and use way C.
4. Open **http://localhost:8000** in Chrome. Allow the microphone when Chrome asks. If the page does not
   open, try http://127.0.0.1:8000.
5. To stop, press Ctrl and C in the terminal.

Port 8000 already in use? Start on another one, and open that port instead:

    PORT=8001 python3 app.py              Mac and Linux
    $env:PORT=8001; py app.py             Windows PowerShell

## B. With Docker

    docker compose up --build

Open **http://localhost:8000** in Chrome. To stop, press Ctrl and C, then run `docker compose down`.

## C. In the browser, with nothing downloaded or installed (GitHub Codespaces)

This runs the app on a GitHub machine and shows it in your browser. It needs the repository on GitHub. GitHub
Free for personal accounts includes 120 core hours of Codespaces a month (60 hours on the smallest machine).

1. On the repository page press **Code**, then the **Codespaces** tab, then **Create codespace on main**.
   If it asks "Do you trust the authors of the files in this folder?", it needs a yes before it will
   open a terminal.
2. When the editor has opened, type in the terminal at the bottom: `python app.py`
3. The app prints `http://localhost:8000`. Codespaces notices it and offers **Open in Browser**. If it does
   not, open the **Ports** tab and click the globe beside port 8000.
4. The page opens on an address ending in `app.github.dev`. It is HTTPS, so Chrome allows the microphone.
5. The address is private: it works only for you, signed in to GitHub. That is enough to try the app and to
   record the demo on the same computer.
6. When you are done, stop the codespace (the blue **Codespaces** corner, then **Stop Current Codespace**).
   It also stops by itself after 30 minutes with no activity in its own tab. Using the app does not
   count as activity. To get longer, set **Default idle timeout** under Settings, Codespaces, on GitHub
   before you create the codespace.

The real Docker check can be done in the same place: in the codespace terminal run
`docker compose up --build` and open port 8000 the same way.

## On a phone

A phone shows the app best: it is how a farmer would use it, and Android usually has voices for all four
languages.

Browsers allow the microphone only on HTTPS or on `localhost`. So an address such as `http://192.168.1.5:8000`
(your computer, reached over Wi-Fi) shows the page, but the round button will not listen. A phone needs an
HTTPS address:

- From a codespace (way C): open the **Ports** tab, right-click port 8000, choose **Port Visibility**, then
  **Public**. Copy the address and open it in Chrome on the phone. Anyone with the address can now open the
  app, so set the port back to **Private** when you have finished.
- Or a hosted copy (see the end of this page).

In Chrome on the phone, the three-dot menu has **Add to Home screen**, then **Install**: the page gets its own
icon and opens full screen, like an app. [android_demo.md](android_demo.md) has the steps for a phone demo
with nothing on a computer.

## Listening and reading aloud, per language

| | What does it | What it needs |
|---|---|---|
| Listening (the round button) | The browser's speech recognition, in `kn-IN`, `hi-IN`, `ta-IN` or `en-IN` | Chrome, and the internet: Chrome sends the sound to Google's speech service |
| Reading the answer aloud | The browser's speech synthesis, with a voice of the device | A voice for that language on the device |

Which voices a device has differs, and the app cannot add one. What is usual:

- English answers are normally read by a voice the device already has.
- Chrome on a laptop has a built-in voice called "Google हिन्दी", so Hindi answers are normally read in Hindi.
- For Tamil and Kannada a laptop needs a system voice. On a Mac: System Settings, Accessibility, Spoken
  Content (Read & Speak on newer versions), System voice, Manage Voices. On Windows 11: Settings, Time &
  language, Speech, then add a voice. A voice is a download, so that is your choice.
- Chrome on Android normally reads Hindi, Tamil and Kannada with Google's voices too.

When the device has no voice for the page's language, nothing breaks: the answer stays on screen in that
language, it is read in English, and the page says so.

To find out how well a browser hears you, open **/check** (for example http://localhost:8000/check?lang=ta),
read the five sentences aloud, and keep the record it writes.

## If the rain answer says the forecast cannot be reached

The app says "The weather forecast is not available just now. Please ask again in a little while." whenever the live forecast
fails. To see why:

1. Open judge mode ("How it decided" at the foot of the page). The step for the forecast gives the reason.
2. The terminal the app runs in prints the full error on a line starting `Forecast not fetched:`.

| Reason shown | What it means | What to do |
|---|---|---|
| this machine could not check the forecast service's certificate | This Python has no usable list of certificates. Usual on a Mac with Python from python.org, and on office networks that re-sign web traffic | On a Mac, run `Install Certificates.command` in the Python folder under Applications, or start with `SSL_CERT_FILE=/etc/ssl/cert.pem python3 app.py`. On an office network, use another network, or way B or C |
| no connection to the forecast service | No internet, or a firewall or proxy in between | Check the connection. Behind an office proxy, use way C |
| the forecast service did not answer within 6 seconds | A slow connection, or the service is busy | Ask again |
| the forecast service answered with HTTP 429 | Too many requests from this address | Wait a few minutes |

The app already makes a second try with the system's own certificate list (`/etc/ssl/cert.pem`) where that
file exists. That second try is tested with a stand-in, not on a real Mac. Certificate checking is never
switched off.

Everything except the weather answer works without the server reaching the internet.

## The settings

All optional. See `.env.example`.

| Setting | Default | Meaning |
|---|---|---|
| `PORT` | `8000` | The port to listen on |
| `HOST` | `127.0.0.1` (Docker: `0.0.0.0`) | The address to listen on |
| `LOG_PAGE` | `own` | `own`: the test log shows one conversation. `all`: it shows every conversation. Keep `own` on a public link |
| `WISPR_FLOW_ONE_LANGUAGE` | not set | Only with a Flow key. Not set: Flow is offered the page's language, then Hindi and English. `1`: the page's language alone |

A page can be opened straight in a language or in judge mode:

    http://localhost:8000/?lang=hi          kn, hi, ta or en
    http://localhost:8000/?judge=1          judge mode
    http://localhost:8000/check?lang=ta     the listening check in Tamil

## A public link (optional)

The hackathon's live link is optional. If you add one, it must be HTTPS, and it must keep working until the
results are out. Any host that can build the `Dockerfile` and put HTTPS in front of port 8000 will do. Leave
`LOG_PAGE` at `own`.

Things to know before choosing a host:

- Free hosting tiers usually put an idle app to sleep, so the first visit after a pause is slow.
- A codespace's public port (above) is fine for a recording, but it stops when the codespace stops.
- A Hugging Face Space built from this `Dockerfile` needs these two lines in the front matter of the Space's
  own README: `sdk: docker` and `app_port: 8000`. Check first whether your Hugging Face plan can create a
  Docker Space.

No hosted copy has been made or tested.
