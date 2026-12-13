"""Download the open datasets used by Simon Mbaya James's portfolio data projects.

All files are public on the Humanitarian Data Exchange (HDX, data.humdata.org).
Run:  python get_data.py      (saves into ./data/raw/)
"""
from pathlib import Path
import urllib.request

HDX = "https://data.humdata.org/dataset"
FILES = {
    # Project 2: displacement trends (IOM DTM, admin levels 0-2, 2014 to latest round)
    "nga-iom-dtm-admin0-2.csv": f"{HDX}/2bec769a-7326-4a5c-83ca-7d32ffabcf5e/resource/7294e599-6a6b-4294-9e93-f38f7e98815f/download/nga-iom-dtm-from-api-admin-0-to-2.csv",
    # Project 1: humanitarian need vs funding (OCHA HNO + FTS)
    "nga_hpc_needs_2025.csv": f"{HDX}/nigeria-humanitarian-needs/resource/eabf27a5-0e1a-451d-949f-6cd13e759749/download/nga_hpc_needs_api_2025.csv",
    "nga_hpc_needs_2024.csv": f"{HDX}/nigeria-humanitarian-needs/resource/a7a94625-3ef4-4c6b-aaad-10a950a38bb7/download/nga_hpc_needs_api_2024.csv",
    "fts_requirements_funding_nga.csv": f"{HDX}/45e19246-bf64-4798-ad45-404926a701ed/resource/9366b64d-b14f-4be8-8782-841be36fa81a/download/fts_requirements_funding_nga.csv",
    "fts_requirements_funding_cluster_nga.csv": f"{HDX}/45e19246-bf64-4798-ad45-404926a701ed/resource/b2b7340f-8788-47fd-9924-279590cfdc2d/download/fts_requirements_funding_cluster_nga.csv",
    "fts_incoming_funding_nga.csv": f"{HDX}/45e19246-bf64-4798-ad45-404926a701ed/resource/a4b756d0-46ea-4e2b-9744-279bd1945e9d/download/fts_incoming_funding_nga.csv",
    # Project 3: child health by state (DHS Program, subnational)
    "dhs-quickstats_subnational_nga.csv": f"{HDX}/6de94d23-f178-458d-ad0b-69a75d9e0b00/resource/e9862feb-121a-4800-a9c1-80ee42a65bfa/download/dhs-quickstats_subnational_nga.csv",
}

def main(out_dir: str = "data/raw") -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        dest = out / name
        if dest.exists():
            print(f"skip {name} (already downloaded)")
            continue
        print(f"get  {name}")
        req = urllib.request.Request(url, headers={"User-Agent": "portfolio-data-projects/1.0"})
        with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
            f.write(r.read())
    print("done")

if __name__ == "__main__":
    main()
