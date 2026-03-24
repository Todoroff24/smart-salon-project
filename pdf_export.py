from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors


def export_pdf(schedule, total_hours, filename, year, month):

    styles = getSampleStyleSheet()

    elements = []

    title = Paragraph(f"WORK SCHEDULE - {month}/{year}", styles["Title"])
    elements.append(title)
    elements.append(Spacer(1,20))

    data = [
        ["Date","Day","Simona Koleva","Radoslav Mladenov","Hours"]
    ]

    for day in schedule:

        shift = day["shift"]

        date = day["date"]

        data.append([
            date,
            day["day"],
            shift,
            shift,
            day["hours"]
        ])

    table = Table(data, colWidths=[90,90,140,140,60])

    table.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.darkgrey),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("GRID",(0,0),(-1,-1),1,colors.black),
        ("ALIGN",(0,0),(-1,-1),"CENTER"),
        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
        ("FONTSIZE",(0,0),(-1,-1),10)
    ]))

    elements.append(table)

    elements.append(Spacer(1,30))

    elements.append(Paragraph(f"Total monthly hours: {total_hours}", styles["Normal"]))

    elements.append(Spacer(1,40))

    elements.append(Paragraph("Employee: Simona Koleva", styles["Normal"]))
    elements.append(Paragraph("Signature: _______________________________", styles["Normal"]))

    elements.append(Spacer(1,40))

    elements.append(Paragraph("Employee: Radoslav Mladenov", styles["Normal"]))
    elements.append(Paragraph("Signature: _______________________________", styles["Normal"]))

    doc = SimpleDocTemplate(filename, pagesize=A4)

    doc.build(elements)