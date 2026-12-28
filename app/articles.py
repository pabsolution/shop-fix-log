"""Plain-English help articles for shop staff."""

from __future__ import annotations

ARTICLES = [
    {
        "slug": "restarting-the-card-machine",
        "title": "Restarting the Card Machine",
        "summary": "What to try when the card machine freezes, declines every card, or will not print a merchant copy.",
        "audience": "Front-of-house staff",
        "steps": [
            "Tell the customer you need a minute and keep the card with you, or ask them to wait by the counter.",
            "Check the machine is plugged in and the charging light is on. If it runs on a cradle, reseat it firmly.",
            "Look at the screen. If it says “offline” or “no connection”, check the shop Wi-Fi or the ethernet cable at the back of the cradle.",
            "Press and hold the power button for 10 seconds until the screen goes dark. Wait 10 seconds, then turn it back on.",
            "Wait until the home screen appears and the machine shows it is ready. This can take up to a minute.",
            "Ask the customer to try the payment once more. If it still fails, offer cash or a different card, then log a fault in Shop Fix Log.",
        ],
        "do_not": [
            "Do not keep retrying the same card more than twice.",
            "Do not open the machine or try to change the paper roll unless a manager has shown you how.",
            "Do not restart the machine in the middle of a payment that is still processing.",
        ],
        "when_to_log": "Log a fault if the machine will not power on, stays offline after a restart, or declines every card for more than a few minutes.",
    },
    {
        "slug": "clearing-a-receipt-printer-jam",
        "title": "Clearing a Receipt Printer Jam",
        "summary": "Safe steps to free stuck receipt paper without damaging the printer.",
        "audience": "Till and kitchen staff",
        "steps": [
            "Pause printing. If a receipt is half-out, do not yank it.",
            "Turn the printer off using the power switch, then unplug it if the jam looks tight.",
            "Open the paper cover using the release lever. Lift the roll out and set it on the counter.",
            "Look for torn paper inside the slot. Pull any scraps out gently in the direction the paper normally feeds.",
            "Check the cutter area for a small scrap. If you cannot see it clearly, stop and ask a supervisor rather than poking with scissors or a knife.",
            "Put the roll back with the paper feeding from underneath, close the cover until it clicks, plug the printer in, and turn it on.",
            "Print a test receipt from the till. If it feeds cleanly, you are done. If it jams again, log a fault.",
        ],
        "do_not": [
            "Do not pull paper backwards through the cutter.",
            "Do not use sharp tools inside the printer.",
            "Do not keep printing if the paper is bunched up or the printer smells hot.",
        ],
        "when_to_log": "Log a fault if the jam returns after a clean reload, the printer will not power on, or receipts print blank.",
    },
    {
        "slug": "troubleshooting-venue-wifi",
        "title": "Troubleshooting Venue Wi-Fi",
        "summary": "A short checklist for staff when card machines, tablets, or the guest Wi-Fi stop connecting.",
        "audience": "All staff",
        "steps": [
            "Ask whether the problem is one device or the whole venue. If only one phone or tablet is affected, toggle that device’s Wi-Fi off and on.",
            "Check that staff devices are on the staff network, not the guest network, if your shop uses two names.",
            "Look at the router or Wi-Fi box, usually in the office or behind the counter. Note which lights are on, off, or flashing.",
            "If the internet light is off, check the router is plugged in and the cable from the wall is seated.",
            "Restart the router: unplug the power, wait 30 seconds, plug it back in, and wait two minutes for the lights to settle.",
            "Reconnect one staff device and try a simple task, such as loading the rota or taking a test card payment if that is safe to do.",
            "If the venue is still offline after the restart, log a fault and use the backup plan your manager has agreed (for example cash-only or mobile hotspot for the card machine).",
        ],
        "do_not": [
            "Do not factory-reset the router. That wipes the shop settings.",
            "Do not share the staff Wi-Fi password with customers.",
            "Do not unplug random cables in the office unless you know which one is the router power.",
        ],
        "when_to_log": "Log a fault if Wi-Fi stays down after a router restart, only part of the venue can connect, or card machines keep dropping offline.",
    },
]


def list_articles() -> list[dict]:
    return [
        {
            "slug": article["slug"],
            "title": article["title"],
            "summary": article["summary"],
            "audience": article["audience"],
        }
        for article in ARTICLES
    ]


def get_article(slug: str) -> dict | None:
    for article in ARTICLES:
        if article["slug"] == slug:
            return article
    return None
