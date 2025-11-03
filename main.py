import io
import textwrap
from typing import Optional, List
from fastapi import FastAPI, Body
from fastapi.responses import StreamingResponse, JSONResponse

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

app = FastAPI(title="Checklist for Shipping Bill - Period Centered Under Amount")

PAGE_WIDTH, PAGE_HEIGHT = A4
ML = 10 * mm
MR = 10 * mm
MT = 16 * mm
MB = 10 * mm

def wrap_text(text: str, max_chars: int):
    if not text:
        return ""
    lines: List[str] = []
    for para in str(text).splitlines():
        if para.strip() == "":
            lines.append("")
        else:
            lines.extend(textwrap.wrap(para, max_chars))
    return "\n".join(lines)

SAMPLE = {
    "printed_on": "26-Mar-2015",
    "sb_no_date": "EXP/12/2378/12-13",
    "party_ref": "",
    "job_no": "EXP/12/2378/12-13",
    "cha": "ADXPR2259QCH001 Clear Cargo Logistik",
    "exporter": "0388008973 PAN No: AAACF0691FFT001\nCREATIVE GARMENTS\nBranch Ser #0\n401,415 SUN INDUSTRIAL ESTATE,\nSUN MILL COMPOUND, LOWER PAREL\nMUMBAI - 400013, INDIA",
    "consignee": "A.X.F. SA CLOTHING & TEXTILE\nMESOGITI AND SOROU,\n14452 METAMORFOSI ATHENS,\nGREECE",
    "port_of_loading": "Sahar Air Cargo",
    "port_of_discharge": "Athinai",
    "port_of_destination": "Athinai",
    "gross_weight": "138.500 KGS",
    "net_weight": "127.900 KGS",
    "total_packages": "7",
    "loose_pkts": "",
    "no_of_cntrs": "",
    "house_awb_no": "",
    "rotation_no_dt": "Rotation123 / 10-Mar-2015",
    "dbk_str_inr": "53942.10",
    "str_amount_inr": "972.90",
    "forex_bank_ac_no": "",
    "dbk_bank_ac_no": "",
    "master_awb_no": "",
    "nature_of_cargo": "P - Non Containerised Packaged",
    "rbi_waiver_no_dt": "",
    "state_of_origin": "MAHARASHTRA",
    "ad_code": "0231054",
    "inv_value": "EUR 8,127.85 (INR 5,40,502.03)",
    "fob_value": "EUR 8,127.85 (INR 5,40,502.03)",
    "inv_no": "CG/273/14-15",
    "nature_of_cntr": "FOB",
    "exch_rate": "1 EUR = 66.5000 INR",
    "unit_price_includes": "None",
    "inv_date": "16-Mar-2015",
    "inv_currency": "EUR",
    "insurance": "",
    "freight": "",
    "discount": "",
    "commission": "5% EUR 406.39",
    "other_deduction": "",
    "packing_charges": "EUR 29.65",
    "nature_of_payment": "AP",
    "marks_nos": "AS PER INVOICE",
    "period_of_payment": "45 days",
    "buyer_name": "SAME AS CONSIGNEE",
    "eou_iec": "EOU12345",
    "factory_address": "",
    "eou_branch_sno": "",
    "items": [
        {
            "sl": 1,
            "qty": "660.000",
            "unit": "PCS",
            "ritc": "62114300",
            "exim": "19",
            "desc": "LADIES READYMADE GARMENTS 65% VISCOSE 35% POLYESTER WOVEN TOPS.",
            "unit_price": "4.470000/PCS",
            "fob_fc": "2950.20",
            "fob_inr": "2961.00",
            "total_fc": "196906.61",
            "pmv_unit": "328.18",
            "total_pmv": "216598.80"
        },
        {
            "sl": 2,
            "qty": "660.000",
            "unit": "PCS",
            "ritc": "62114300",
            "exim": "19",
            "desc": "LADIES READYMADE GARMENTS 65% VISCOSE 35% POLYESTER WOVEN TOPS.",
            "unit_price": "7.800000/PCS",
            "fob_fc": "5148.00",
            "fob_inr": "5166.85",
            "total_fc": "343595.42",
            "pmv_unit": "572.66",
            "total_pmv": "377955.60"
        }
    ]
}

@app.get("/sample_json")
async def sample_json():
    return JSONResponse(SAMPLE)

@app.post("/generate_pdf")
@app.get("/generate_pdf")
async def generate_pdf(payload: Optional[dict] = Body(None)):
    data = SAMPLE.copy()
    if isinstance(payload, dict):
        data.update(payload)

    buffer = io.BytesIO()

    styles = getSampleStyleSheet()
    normal = ParagraphStyle("normal", parent=styles["Normal"], fontName="Helvetica", fontSize=8, leading=9)
    small_bold = ParagraphStyle("small_bold", parent=normal, fontName="Helvetica-Bold", fontSize=8)
    title = ParagraphStyle("title", parent=small_bold, alignment=TA_CENTER, fontSize=12, leading=14)
    center_small = ParagraphStyle("center_small", parent=normal, alignment=TA_CENTER)
    right_small = ParagraphStyle("right_small", parent=normal, alignment=TA_RIGHT)

    def _draw_header_footer(canvas_obj, doc_obj):
        canvas_obj.saveState()
        canvas_obj.setFont("Helvetica", 8)
        canvas_obj.drawString(ML, PAGE_HEIGHT - MT + 6, f"Printed On : {data.get('printed_on','')}")
        canvas_obj.setFont("Helvetica-Bold", 12)
        canvas_obj.drawCentredString(PAGE_WIDTH / 2, PAGE_HEIGHT - MT + 6, "Checklist for Shipping Bill")
        canvas_obj.setFont("Helvetica", 8)
        canvas_obj.drawRightString(PAGE_WIDTH - MR, PAGE_HEIGHT - MT + 6, f"Page #{canvas_obj.getPageNumber()}")
        canvas_obj.restoreState()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=ML,
        rightMargin=MR,
        topMargin=MT + 8,
        bottomMargin=MB,
    )

    story = []

    # Top rows
    sb_row = [
        Paragraph("<b>SB No. / Date</b>", small_bold),
        Paragraph(str(data.get("sb_no_date", "")), normal),
        Paragraph("<b>Party Ref</b>", small_bold),
        Paragraph(str(data.get("party_ref", "")), normal),
    ]
    t = Table([sb_row], colWidths=[60, 220, 60, (PAGE_WIDTH - ML - MR) - (60 + 220 + 60)])
    t.setStyle(TableStyle([("VALIGN", (0,0), (-1,-1), "TOP"), ("LEFTPADDING", (0,0), (-1,-1), 0)]))
    story.append(t)
    story.append(Spacer(1, 4))

    # Job No & CHA (left)
    left_job_cha = Paragraph("<b>Job No:</b> " + str(data.get("job_no", "")) + "<br/><b>CHA:</b> " + str(data.get("cha", "")), normal)
    t = Table([[left_job_cha, Paragraph("", normal)]], colWidths=[(PAGE_WIDTH - ML - MR) * 0.6, (PAGE_WIDTH - ML - MR) * 0.4])
    t.setStyle(TableStyle([("VALIGN", (0,0), (-1,-1), "TOP")]))
    story.append(t)
    story.append(Spacer(1, 6))

    # Exporter & Consignee
    exporter_p = Paragraph("<b>EXPORTER DETAILS</b><br/>" + wrap_text(data.get("exporter", ""), 70).replace("\n","<br/>"), normal)
    consignee_p = Paragraph("<b>CONSIGNEE</b><br/>" + wrap_text(data.get("consignee", ""), 70).replace("\n","<br/>"), normal)
    t = Table([[exporter_p, consignee_p]], colWidths=[(PAGE_WIDTH - ML - MR)/2.0]*2)
    t.setStyle(TableStyle([("VALIGN", (0,0), (-1,-1), "TOP"), ("LEFTPADDING",(0,0),(-1,-1),0)]))
    story.append(t)
    story.append(Spacer(1, 6))

    # Paired details
    left_pairs = [
        ("Port Of Loading", data.get("port_of_loading", "")),
        ("Port Of Discharge", data.get("port_of_discharge", "")),
        ("Port Of Destination", data.get("port_of_destination", "")),
        ("Gross Weight", data.get("gross_weight", "")),
        ("State of Origin", data.get("state_of_origin", "")),
        ("Ad. Code", data.get("ad_code", "")),
    ]
    right_pairs = [
        ("Total Packages", data.get("total_packages", "")),
        ("Loose pkts.", data.get("loose_pkts", "")),
        ("Net Weight", data.get("net_weight", "")),
        ("No Of Cntrs", data.get("no_of_cntrs", "")),
        ("House AWB No", data.get("house_awb_no", "")),
        ("Rotation No/Dt.", data.get("rotation_no_dt", "")),
    ]
    pairs = []
    maxlen = max(len(left_pairs), len(right_pairs))
    for i in range(maxlen):
        l = left_pairs[i] if i < len(left_pairs) else ("", "")
        r = right_pairs[i] if i < len(right_pairs) else ("", "")
        pairs.append([
            Paragraph(f"<b>{l[0]}:</b>", normal), Paragraph(str(l[1]), normal),
            Paragraph(f"<b>{r[0]}:</b>", normal), Paragraph(str(r[1]), normal)
        ])
    colw = [(PAGE_WIDTH-ML-MR)*0.18, (PAGE_WIDTH-ML-MR)*0.32, (PAGE_WIDTH-ML-MR)*0.18, (PAGE_WIDTH-ML-MR)*0.32]
    t = Table(pairs, colWidths=colw)
    t.setStyle(TableStyle([
        ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("LEFTPADDING",(0,0),(-1,-1),0),
        ("RIGHTPADDING",(0,0),(-1,-1),4),
        ("BOTTOMPADDING",(0,0),(-1,-1),2),
    ]))
    story.append(t)
    story.append(Spacer(1, 6))

    # Invoice details left + small right info
    inv_items = [
        ("Inv. Value", data.get("inv_value","")),
        ("FOB Value", data.get("fob_value","")),
        ("Inv. No", data.get("inv_no","")),
        ("Nature of cntr", data.get("nature_of_cntr","")),
        ("Exch. Rate", data.get("exch_rate","")),
    ]
    inv_rows = [[Paragraph(f"<b>{lbl}:</b>", normal), Paragraph(str(val), normal)] for lbl, val in inv_items]
    inv_table = Table(inv_rows, colWidths=[90, 170])
    inv_table.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"), ("LEFTPADDING",(0,0),(-1,-1),0)]))

    right_info = [
        [Paragraph("<b>Unit Price Includes</b>", normal), Paragraph(str(data.get("unit_price_includes","")), normal)],
        [Paragraph("<b>Inv. Date</b>", normal), Paragraph(str(data.get("inv_date","")), normal)],
        [Paragraph("<b>Inv. Currency</b>", normal), Paragraph(str(data.get("inv_currency","")), normal)],
    ]
    right_info_table = Table(right_info, colWidths=[80, 80])
    right_info_table.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"), ("LEFTPADDING",(0,0),(-1,-1),0)]))

    t = Table([[inv_table, right_info_table]], colWidths=[(PAGE_WIDTH-ML-MR)*0.60, (PAGE_WIDTH-ML-MR)*0.40])
    t.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP")]))
    story.append(t)
    story.append(Spacer(1, 4))

    # Money block (left) — we will center the Period under the Amount column by adding a full-width helper table BELOW the money table.
    def parse_money_field(val: str):
        if not val:
            return ("", "", "")
        parts = val.split()
        if len(parts) >= 3:
            return (parts[0], parts[1], " ".join(parts[2:]))
        if len(parts) == 2:
            return ("", parts[0], parts[1])
        return ("", "", val)

    money_labels = [
        ("Insurance", data.get("insurance","")),
        ("Freight", data.get("freight","")),
        ("Discount", data.get("discount","")),
        ("Commission", data.get("commission","")),
        ("Other Deduction", data.get("other_deduction","")),
        ("Packing Charges", data.get("packing_charges","")),
    ]

    money_data = [[Paragraph("", normal), Paragraph("<b>Rate</b>", center_small), Paragraph("<b>Currency</b>", center_small), Paragraph("<b>Amount</b>", center_small)]]
    for lbl, val in money_labels:
        r, ccy, amt = parse_money_field(val)
        money_data.append([Paragraph(f"<b>{lbl}:</b>", normal), Paragraph(r, normal), Paragraph(ccy, normal), Paragraph(amt, right_small)])

    full_inner_width = PAGE_WIDTH - ML - MR
    left_block_width = full_inner_width * 0.68
    right_block_width = full_inner_width - left_block_width
    amount_col_width = left_block_width * 0.32

    per_row_height = 11
    money_tbl = Table(money_data, colWidths=[left_block_width * 0.32, left_block_width * 0.18, left_block_width * 0.18, amount_col_width],
                      rowHeights=[per_row_height] * len(money_data))
    money_tbl.setStyle(TableStyle([
        ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("ALIGN",(1,0),(3,0),"CENTER"),
        ("ALIGN",(3,1),(3,-1),"RIGHT"),
        ("LEFTPADDING",(0,0),(-1,-1),2),
        ("RIGHTPADDING",(0,0),(-1,-1),4),
        ("BOTTOMPADDING",(0,0),(-1,-1),1),
        ("TOPPADDING",(0,0),(-1,-1),1),
    ]))

    # Place money table full-width left, and a right blank column to keep layout consistent
    outer_money = Table([[money_tbl, Paragraph("", normal)]], colWidths=[left_block_width, right_block_width])
    outer_money.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP")]))
    story.append(outer_money)

    # Now add a helper full-width row to center the Period under the Amount column:
    # The helper has 3 columns: [left filler, amount column width, right filler]
    # left filler width = left_block_width - amount_col_width
    # middle width = amount_col_width
    # right filler width = remaining (should be right_block_width)
    left_filler_w = left_block_width - amount_col_width
    middle_w = amount_col_width
    right_filler_w = full_inner_width - left_filler_w - middle_w

    period_para = Paragraph(f"<b>Period Of Payment</b><br/>{data.get('period_of_payment','')}", center_small)
    helper = Table([[Paragraph("", normal), period_para, Paragraph("", normal)]], colWidths=[left_filler_w, middle_w, right_filler_w])
    helper.setStyle(TableStyle([
        ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("ALIGN",(1,0),(1,0),"CENTER"),
        ("LEFTPADDING",(0,0),(-1,-1),0),
        ("RIGHTPADDING",(0,0),(-1,-1),0),
        ("TOPPADDING",(0,0),(-1,-1),2),
        ("BOTTOMPADDING",(0,0),(-1,-1),2),
    ]))
    # add a little vertical space so the period comes below the money rows visually
    story.append(Spacer(1, 2))
    story.append(helper)
    story.append(Spacer(1, 6))

    # Nature & Marks on left
    nm = Table([
        [Paragraph("<b>Nature Of Payment:</b>", small_bold), Paragraph(str(data.get("nature_of_payment","")), normal)],
        [Paragraph("<b>Marks & Nos:</b>", small_bold), Paragraph(str(data.get("marks_nos","")), normal)]
    ], colWidths=[110, left_block_width - 110])
    nm.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"), ("LEFTPADDING",(0,0),(-1,-1),0)]))
    nm_outer = Table([[nm, Paragraph("", normal)]], colWidths=[left_block_width, right_block_width])
    nm_outer.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP")]))
    story.append(nm_outer)
    story.append(Spacer(1, 6))

    # Buyer & EOU: place EOU IEC on LEFT under buyer (as requested)
    buyer_eou = Table([
        [Paragraph("<b>Buyer's Name & Address</b>", normal), Paragraph(str(data.get("buyer_name","")), normal)],
        [Paragraph("<b>EOU IEC</b>", normal), Paragraph(str(data.get("eou_iec","")), normal)]
    ], colWidths=[120, left_block_width - 120])
    buyer_eou.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"), ("LEFTPADDING",(0,0),(-1,-1),0)]))

    right_side_info = Table([
        [Paragraph("<b>EOU Branch SNo</b>", normal), Paragraph(str(data.get("eou_branch_sno","")), normal)],
        [Paragraph("<b>Factory Address</b>", normal), Paragraph(str(data.get("factory_address","")), normal)]
    ], colWidths=[right_block_width * 0.5, right_block_width * 0.5])
    combined_buyer = Table([[buyer_eou, right_side_info]], colWidths=[left_block_width, right_block_width])
    combined_buyer.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP")]))
    story.append(combined_buyer)
    story.append(Spacer(1, 8))

    # ITEM DETAILS heading and table
    story.append(Paragraph("ITEM DETAILS", title))
    story.append(Spacer(1, 6))

    table_width = full_inner_width
    col_widths = [36, 52, 78, table_width * 0.39, 62, 56, 70]
    header_row = [
        Paragraph("<b>Sl No</b>", center_small),
        Paragraph("<b>Qty<br/>Unit</b>", center_small),
        Paragraph("<b>RITC<br/>Exim Code<br/>NFEI Catg</b>", center_small),
        Paragraph("<b>Description<br/>Unit Price / Unit<br/>FOB Val(FC)<br/>FOB Val(INR)</b>", center_small),
        Paragraph("<b>Total Value(FC)</b>", center_small),
        Paragraph("<b>PMV/Unit</b>", center_small),
        Paragraph("<b>Total PMV</b>", center_small),
    ]

    tbl_data = [header_row]
    for it in data.get("items", []):
        desc_text = wrap_text(it.get("desc", ""), 90).replace("\n","<br/>")
        desc_para = Paragraph(
            desc_text + "<br/><b>Unit Price:</b> " + str(it.get("unit_price","")) +
            "<br/><b>FOB Val(FC):</b> " + str(it.get("fob_fc","")) +
            "<br/><b>FOB Val(INR):</b> " + str(it.get("fob_inr","")),
            normal
        )
        qty_para = Paragraph(f"{it.get('qty','')}<br/>{it.get('unit','')}", normal)
        ritc_para = Paragraph(f"{it.get('ritc','')}<br/>{it.get('exim','')}", normal)
        row = [
            Paragraph(str(it.get("sl","")), normal),
            qty_para,
            ritc_para,
            desc_para,
            Paragraph(str(it.get("total_fc","")), right_small),
            Paragraph(str(it.get("pmv_unit","")), right_small),
            Paragraph(str(it.get("total_pmv","")), right_small),
        ]
        tbl_data.append(row)

    items_table = Table(tbl_data, colWidths=col_widths, repeatRows=1)
    items_table.setStyle(TableStyle([
        ("GRID",(0,0),(-1,-1),0.45,colors.black),
        ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("FONTSIZE",(0,0),(-1,-1),8),
        ("ALIGN",(4,1),(6,-1),"RIGHT"),
        ("LEFTPADDING",(0,0),(-1,-1),3),
        ("RIGHTPADDING",(0,0),(-1,-1),3),
        ("BOTTOMPADDING",(0,0),(-1,-1),3),
        ("TOPPADDING",(0,0),(-1,-1),3),
    ]))
    story.append(items_table)
    story.append(Spacer(1, 8))

    # Totals (right aligned)
    total_pmv = 0.0
    for it in data.get("items", []):
        try:
            total_pmv += float(str(it.get("total_pmv","0")).replace(",", ""))
        except:
            pass

    totals = [
        [Paragraph("", normal), Paragraph("<b>Total PMV</b>", right_small), Paragraph(f"{total_pmv:,.2f}", right_small)],
        [Paragraph("", normal), Paragraph("<b>Total PMV (Gross)</b>", right_small), Paragraph(f"{total_pmv:,.2f}", right_small)],
    ]
    totals_tbl = Table(totals, colWidths=[full_inner_width * 0.5, full_inner_width * 0.26, full_inner_width * 0.24])
    totals_tbl.setStyle(TableStyle([("ALIGN",(2,0),(2,-1),"RIGHT"), ("LEFTPADDING",(0,0),(-1,-1),4)]))
    story.append(totals_tbl)

    story.append(Spacer(1, 8))
    story.append(Paragraph("Powered by Live Impex (Softlink)", ParagraphStyle("foot", parent=normal, alignment=TA_RIGHT, fontSize=7)))

    # Build PDF
    doc.build(story, onFirstPage=_draw_header_footer, onLaterPages=_draw_header_footer)

    buffer.seek(0)
    return StreamingResponse(buffer, media_type="application/pdf",
                             headers={"Content-Disposition": "attachment; filename=checklist_shipping_bill_period_centered.pdf"})