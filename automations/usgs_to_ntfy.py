"""Send earthquakes above magnitude 5 from the past day as ntfy notifications."""

import os
import sys

import httpx
from dotenv import load_dotenv

# USGS real-time feed: earthquakes of magnitude 4.5 and up from the past day.
USGS_URL = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_day.geojson"
NTFY_URL = "https://ntfy.sh"
MIN_MAGNITUDE = 5.0


def get_new_events(min_magnitude=MIN_MAGNITUDE):
    """Ask USGS for the past day's earthquakes above the minimum magnitude."""
    response = httpx.get(USGS_URL, timeout=10)
    response.raise_for_status()  # stop with an error if the request failed

    events = []
    for feature in response.json()["features"]:
        quake = feature["properties"]
        if quake["mag"] is None or quake["mag"] <= min_magnitude:
            continue
        events.append(
            {
                "id": feature["id"],
                "magnitude": quake["mag"],
                "place": quake["place"] or "Unknown place",
                "url": quake["url"],
            }
        )
    return events


def send_notification(topic, event):
    """Send one earthquake to your ntfy topic."""
    message = f"Magnitude {event['magnitude']} - {event['place']}"
    response = httpx.post(
        f"{NTFY_URL}/{topic}",
        content=message.encode("utf-8"),
        headers={
            "Title": "Earthquake alert",
            "Click": event["url"],  # tapping the notification opens the details
        },
        timeout=10,
    )
    response.raise_for_status()


def main():
    load_dotenv()  # read settings from the .env file
    dry_run = "--dry-run" in sys.argv  # show the earthquakes without sending them

    events = get_new_events()
    print(f"Found {len(events)} earthquake(s) above magnitude {MIN_MAGNITUDE}")

    for event in events:
        if dry_run:
            print(ascii(f"{event['id']}: M{event['magnitude']} - {event['place']}"))
        else:
            print(f"Sending earthquake {event['id']}")
            send_notification(os.environ["NTFY_TOPIC"], event)


if __name__ == "__main__":
    main()
