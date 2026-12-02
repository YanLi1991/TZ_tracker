
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from zoneinfo import ZoneInfo

URL = "https://diablo2.io/tzonetracker.php"

def get_next_terror_zone():
    response = requests.get(
        URL,
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=15
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    # Locate the Terror Zone tracker table
    table = soup.select_one("table.tzone-table")

    if not table:
        raise RuntimeError("Terror Zone table not found")

    # Find the row whose first column says Next
    for row in table.select("tbody tr"):
        cells = row.find_all("td", recursive=False)

        if len(cells) < 2:
            continue

        label = cells[0].get_text(" ", strip=True)

        if not label.startswith("Next"):
            continue

        # Extract scheduled UTC timestamp
        timestamp = cells[0].select_one("code.z-utc")
        next_time = None

        if timestamp:
            utc_time = datetime.fromisoformat(
                timestamp.get_text(strip=True).replace("Z", "+00:00")
            )
            next_time = utc_time.astimezone(
                ZoneInfo("America/Toronto")
            )

        # Extract all zone names in the Next row
        zones = [
            link.get_text(" ", strip=True)
            for link in cells[1].select("a.ajax_link")
        ]

        return {
            "zones": zones,
            "time": next_time.strftime("%Y-%m-%d %I:%M %p %Z")
                    if next_time else None
        }

    raise RuntimeError("Next Terror Zone not found")


if __name__ == "__main__":
    result = get_next_terror_zone()

    print("Next Terror Zone:")
    for zone in result["zones"]:
        print(f"  - {zone}")

    print("Starts at:", result["time"])
