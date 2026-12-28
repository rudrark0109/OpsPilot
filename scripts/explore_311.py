import httpx
import json
from opspilot.clients.socrata import SocrataClient

def main() -> None:
    with httpx.Client(timeout=60.0) as http:
        client = SocrataClient(http=http)
        all_rows = []
        rows = ()
        for offset in range(0, 100000, 10000):
            rows = client.fetch_page(
                where=None,
                order="unique_key ASC",
                limit = 10000,
                offset = offset,
            )

            all_rows.extend(rows)
            print(f"Fetched {len(all_rows)} records")

            if len(rows)<10000:
                break

        print(json.dumps(all_rows[0], indent=1))
        # print(json.dumps(rows[0], indent=4))
        # print(rows[0].keys())
        # print(len(rows[0]))
        # for row in rows:
        #     print(row.get('unique_key'), len(row))

if __name__ == "__main__":
    main()
