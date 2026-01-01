import pandas as pd
from pathlib import Path

def write_excel(data:list, insight:str)-> str:
    path = Path("reports/generated/returns_report.xlsx")
    df = pd.DataFrame(data)

    with pd.ExcelWriter(path,engine="xlsxwriter") as writer:
        df.to_excel(writer, sheet_name="Summary", index=False)

        workbook = writer.book
        worksheet = workbook.add_worksheet("Findings")
        worksheet.write("A1", insight)

    return str(path)

