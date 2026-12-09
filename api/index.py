"""Krishi Voice on Vercel, in Mumbai: the same app as "python app.py", run as one Vercel Function.

vercel.json pins this function to Vercel's Mumbai region (bom1) and sends every address to it, so the app answers
every request itself, as it does on Render or on a laptop: the same pages, the same API, and "Cache-Control:
no-store" on every reply. Nothing in krishi_voice changes for this.

Why Mumbai: data.gov.in refused the connection from Render's server outside India, so live mandi prices could not
be read there. From here, data.gov.in is asked from an address in India.

Memory is the function's own, as on any single server. Conversations, the test log and sellers' listings live while
Vercel keeps the function warm, and are gone when it is stopped after a quiet spell or replaced by a new deployment.
When many people use the app at once, Vercel may start a second copy, and each copy has its own memory.

Settings are the same environment variables as for app.py (see .env.example), entered in the Vercel project under
Settings, Environment Variables: DATA_GOV_IN_API_KEY turns on live prices. A change takes effect at the next deployment.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from krishi_voice.server import App, make_handler  # noqa: E402


class handler(make_handler(App())):  # noqa: N801  (Vercel looks for a top-level class with this name)
    """Every request, answered by the app's own handler."""
