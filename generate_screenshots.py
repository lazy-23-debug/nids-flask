"""
Generate realistic UI screenshot mockups for the thesis document.
Each screenshot is saved as PNG in static/screenshots/.
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(__file__), 'static', 'screenshots')
os.makedirs(OUT, exist_ok=True)

W, H = 1280, 800
BG     = (13,  17,  23)
CARD   = (22,  27,  34)
BORDER = (48,  54,  61)
ACCENT = (31, 111, 235)
GREEN  = (63, 185,  80)
RED    = (248,  81,  73)
YELLOW = (210, 153,  34)
TEXT   = (230, 237, 243)
MUTED  = (125, 133, 144)
SIDEBAR_W = 220

try:
    FONT_B = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 13)
    FONT_S = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 11)
    FONT_T = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
    FONT_H = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 28)
    FONT_XS= ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 9)
except Exception:
    FONT_B = FONT_S = FONT_T = FONT_H = FONT_XS = ImageFont.load_default()


def rect(d, xy, fill, radius=6, outline=None):
    x1,y1,x2,y2 = xy
    d.rounded_rectangle([x1,y1,x2,y2], radius=radius, fill=fill,
                        outline=outline or fill, width=1)


def sidebar(d, active_idx=0):
    d.rectangle([0,0,SIDEBAR_W,H], fill=CARD)
    d.rectangle([SIDEBAR_W,0,SIDEBAR_W+1,H], fill=BORDER)
    rect(d, [12,12,48,48], ACCENT, 8)
    d.text((54,14), "NIDS", font=FONT_B, fill=TEXT)
    d.text((54,28), "Threat Detection", font=FONT_XS, fill=MUTED)
    items = ["📊 Dashboard","📡 Live Monitor","🚨 Alerts","🔍 Analyze","📄 Reports","⚙️ Settings"]
    for i,item in enumerate(items):
        y = 80 + i*44
        if i == active_idx:
            rect(d,[8,y-2,SIDEBAR_W-8,y+30], (31,111,235,40), 6)
            d.text((20,y+6), item, font=FONT_B, fill=(56,139,253))
        else:
            d.text((20,y+6), item, font=FONT_B, fill=MUTED)
    rect(d,[0,H-54,SIDEBAR_W,H], CARD)
    d.rectangle([0,H-54,SIDEBAR_W,H-53], fill=BORDER)
    rect(d,[12,H-42,36,H-18], ACCENT, 50)
    d.text((14,H-37), "A", font=FONT_B, fill=TEXT)
    d.text((42,H-41), "admin", font=FONT_B, fill=TEXT)
    d.text((42,H-27), "Administrator", font=FONT_XS, fill=MUTED)


def topbar(d, title):
    d.rectangle([SIDEBAR_W,0,W,50], fill=CARD)
    d.rectangle([SIDEBAR_W,50,W,51], fill=BORDER)
    d.text((SIDEBAR_W+20,15), title, font=FONT_T, fill=TEXT)
    rect(d,[W-130,14,W-120,24], GREEN, 50)
    d.text((W-114,14), "System Active", font=FONT_XS, fill=MUTED)
    d.text((W-20,14), "26 Jun 2025", font=FONT_XS, fill=MUTED)


def stat_card(d, x, y, w, label, value, sub, colour=ACCENT):
    rect(d,[x,y,x+w,y+80], CARD, outline=BORDER)
    d.text((x+14,y+12), label.upper(), font=FONT_XS, fill=MUTED)
    d.text((x+14,y+30), str(value), font=FONT_H, fill=colour)
    d.text((x+14,y+64), sub, font=FONT_XS, fill=MUTED)


# ────────────────────────────────────────────────────────────────────────────
# 1. Login page
def make_login():
    img = Image.new('RGB', (W,H), BG)
    d = ImageDraw.Draw(img)
    cx, cy = W//2, H//2
    rect(d,[cx-200,cy-240,cx+200,cy+200], CARD, 12, BORDER)
    rect(d,[cx-28,cy-220,cx+28,cy-164], ACCENT, 10)
    d.text((cx-16,cy-208), "🛡", font=FONT_T, fill=TEXT)
    d.text((cx-68,cy-150), "NIDS Platform", font=FONT_T, fill=TEXT)
    d.text((cx-120,cy-125), "Intelligent Network Intrusion Detection System", font=FONT_XS, fill=MUTED)
    for i,(lbl,ph,pw) in enumerate([("Username","Enter username",False),("Password","••••••••••",True)]):
        oy = cy-80 + i*60
        d.text((cx-180,oy), lbl, font=FONT_S, fill=MUTED)
        rect(d,[cx-180,oy+16,cx+180,oy+38], (28,35,46), 6, BORDER)
        d.text((cx-172,oy+22), ph, font=FONT_S, fill=MUTED)
    rect(d,[cx-180,cy+60,cx+180,cy+84], ACCENT, 6)
    d.text((cx-22,cy+65), "Sign In", font=FONT_B, fill=TEXT)
    d.text((cx-80,cy+104), "Don't have an account?  Create one", font=FONT_XS, fill=MUTED)
    img.save(f"{OUT}/01_login.png")
    print("Saved 01_login.png")


# 2. Dashboard
def make_dashboard():
    img = Image.new('RGB', (W,H), BG)
    d = ImageDraw.Draw(img)
    sidebar(d, 0)
    topbar(d, "Security Dashboard")
    mx = SIDEBAR_W+16
    sw = (W - mx - 16*5)//4
    stat_card(d,mx,62,sw,"Total Traffic","1,842","All time",ACCENT)
    stat_card(d,mx+sw+16,62,sw,"Attacks Detected","847","46% of traffic",RED)
    stat_card(d,mx+sw*2+32,62,sw,"Open Alerts","23","Awaiting review",YELLOW)
    stat_card(d,mx+sw*3+48,62,sw,"Critical Alerts","4","Immediate action",RED)
    cw = (W - mx - 28)
    rect(d,[mx,156,mx+cw*2//3,430], CARD,8,BORDER)
    d.text((mx+14,166), "Traffic Analysis – Last 24 Hours", font=FONT_B, fill=TEXT)
    for i in range(12):
        bx = mx+20+i*38; nh=40+i*5; ah=int(nh*0.45)
        rect(d,[bx,380-nh,bx+14,380], (63,185,80,160),3)
        rect(d,[bx+16,380-ah,bx+28,380], (248,81,73,160),3)
    rect(d,[mx+cw*2//3+12,156,W-16,430], CARD,8,BORDER)
    d.text((mx+cw*2//3+26,166), "Attack Distribution", font=FONT_B, fill=TEXT)
    for i,(lbl,col,pct) in enumerate([("Normal",GREEN,45),("DoS",RED,30),("Probe",YELLOW,10),("R2L",(255,140,0),10),("U2R",(255,107,107),5)]):
        oy = 200+i*42
        rect(d,[mx+cw*2//3+26,oy,mx+cw*2//3+40,oy+14], col,3)
        d.text((mx+cw*2//3+46,oy), lbl, font=FONT_S, fill=TEXT)
        d.text((W-40,oy), f"{pct}%", font=FONT_S, fill=MUTED)
    rect(d,[mx,444,mx+cw*2//3,H-16], CARD,8,BORDER)
    d.text((mx+14,454), "Recent Alerts", font=FONT_B, fill=TEXT)
    hdrs=["Time","Source IP","Type","Severity","Status"]
    for i,h in enumerate(hdrs):
        d.text((mx+14+i*110,474), h, font=FONT_XS, fill=MUTED)
    rows=[("14:22","192.168.1.105","DoS","High","Open"),("14:18","10.0.0.43","Probe","Medium","Open"),("14:10","172.16.0.22","R2L","High","Resolved"),("14:05","192.168.2.88","U2R","Critical","Open")]
    for j,row in enumerate(rows):
        oy=492+j*26
        for i,cell in enumerate(row):
            col=MUTED if i in(0,) else (RED if cell in("DoS","R2L","High","Open") else (YELLOW if cell=="Medium" else (GREEN if cell=="Resolved" else (255,107,107) if cell in("U2R","Critical") else TEXT)))
            d.text((mx+14+i*110,oy), cell, font=FONT_XS, fill=col)
    img.save(f"{OUT}/02_dashboard.png")
    print("Saved 02_dashboard.png")


# 3. Live monitor
def make_monitor():
    img = Image.new('RGB', (W,H), BG)
    d = ImageDraw.Draw(img)
    sidebar(d,1)
    topbar(d,"Live Traffic Monitor")
    mx=SIDEBAR_W+16
    rect(d,[mx,62,W-16,86], RED, 6)
    d.text((mx+14,70), "● LIVE  —  Packets captured: 2,341  |  ▶ Streaming  |  ↺ Refresh", font=FONT_S, fill=TEXT)
    stat_card(d,mx,100,(W-mx-64)//4,"Captured","2341","Real-time")
    stat_card(d,mx+(W-mx-64)//4+16,100,(W-mx-64)//4,"Attacks","874","37%",RED)
    stat_card(d,mx+(W-mx-64)//4*2+32,100,(W-mx-64)//4,"Normal","1467","63%",GREEN)
    stat_card(d,mx+(W-mx-64)//4*3+48,100,(W-mx-64)//4,"Avg Conf","87.3","% confidence",ACCENT)
    rect(d,[mx,194,W-16,H-16], CARD,8,BORDER)
    d.text((mx+14,204), "📡 Packet Feed", font=FONT_B, fill=TEXT)
    cols=["Time","Source IP","Dest IP","Proto","Service","Classification","Conf","Status"]
    for i,c in enumerate(cols): d.text((mx+14+i*120,224), c, font=FONT_XS, fill=MUTED)
    d.rectangle([mx,238,W-16,239], fill=BORDER)
    rows=[("14:30:01","203.0.113.45","192.168.1.10","TCP","HTTP","DoS","91.2%","ATTACK"),("14:30:04","198.51.100.2","192.168.1.5","UDP","DNS","Normal","94.1%","CLEAN"),("14:30:07","192.0.2.88","192.168.1.20","TCP","SSH","Probe","76.8%","ATTACK"),("14:30:10","172.16.0.14","192.168.1.3","TCP","FTP","R2L","88.3%","ATTACK"),("14:30:14","10.0.0.99","192.168.1.8","TCP","HTTPS","Normal","96.2%","CLEAN"),("14:30:17","192.0.2.55","192.168.1.15","TCP","Telnet","U2R","93.7%","ATTACK"),("14:30:21","198.51.100.8","192.168.1.12","UDP","DNS","Normal","97.1%","CLEAN"),]
    for j,row in enumerate(rows):
        oy=242+j*32
        is_atk = row[7]=="ATTACK"
        if is_atk: d.rectangle([mx,oy,mx+3,oy+30], fill=RED)
        else: d.rectangle([mx,oy,mx+3,oy+30], fill=GREEN)
        if j%2==0: d.rectangle([mx+3,oy,W-16,oy+30], fill=(20,26,33))
        for i,cell in enumerate(row):
            col=(RED if cell=="ATTACK" else (GREEN if cell=="CLEAN" else (RED if cell in("DoS","R2L","U2R") else (YELLOW if cell=="Probe" else (TEXT if i not in(0,) else MUTED)))))
            d.text((mx+14+i*120,oy+8), cell, font=FONT_XS, fill=col)
    img.save(f"{OUT}/03_monitor.png")
    print("Saved 03_monitor.png")


# 4. Alerts
def make_alerts():
    img = Image.new('RGB', (W,H), BG)
    d = ImageDraw.Draw(img)
    sidebar(d,2)
    topbar(d,"Security Alerts")
    mx=SIDEBAR_W+16
    rect(d,[mx,62,W-16,90], CARD,6,BORDER)
    for i,(lbl,active) in enumerate([("All","Status:"),("Open",""),("Resolved","")]):
        rect(d,[mx+14+i*80,68,mx+70+i*80,84], ACCENT if i==1 else (28,35,46), 20, ACCENT if i==1 else BORDER)
        d.text((mx+22+i*80,72), lbl, font=FONT_XS, fill=TEXT if i==1 else MUTED)
    for i,(lbl,) in enumerate([("Critical",),("High",),("Medium",),("Low",)]):
        rect(d,[mx+270+i*80,68,mx+330+i*80,84], (28,35,46), 20, BORDER)
        d.text((mx+278+i*80,72), lbl, font=FONT_XS, fill=MUTED)
    rect(d,[mx,100,W-16,H-16], CARD,8,BORDER)
    d.text((mx+14,110), "🚨 Alerts (47)", font=FONT_B, fill=TEXT)
    hdrs=["#","Timestamp","Source IP","Dest IP","Attack","Severity","Conf","Description","Status"]
    for i,h in enumerate(hdrs): d.text((mx+8+i*115,130), h, font=FONT_XS, fill=MUTED)
    d.rectangle([mx,144,W-16,145], fill=BORDER)
    rows=[("1","2025-06-26 14:22","203.0.113.45","192.168.1.10","DoS","High","91.2%","DoS attack via HTTP flood","Open"),("2","2025-06-26 14:18","10.0.0.43","192.168.1.5","Probe","Medium","76.8%","Port scan detected","Open"),("3","2025-06-26 14:10","172.16.0.22","192.168.1.20","U2R","Critical","93.7%","Privilege escalation attempt","Open"),("4","2025-06-26 14:05","192.0.2.88","192.168.1.3","R2L","High","88.3%","Brute force on FTP","Resolved"),("5","2025-06-26 13:58","198.51.100.2","192.168.1.8","DoS","High","87.5%","SYN flood attack","Open"),]
    for j,row in enumerate(rows):
        oy=148+j*38
        if j%2==0: d.rectangle([mx,oy,W-16,oy+37], fill=(17,23,31))
        for i,cell in enumerate(row):
            col=(RED if cell in("Open","High","DoS","R2L") else (255,107,107) if cell=="Critical" else (YELLOW if cell=="Medium" else (GREEN if cell=="Resolved" else (MUTED if i in(0,1) else TEXT))))
            d.text((mx+8+i*115,oy+12), cell[:18], font=FONT_XS, fill=col)
        rect(d,[W-80,oy+8,W-48,oy+28], GREEN,4)
        d.text((W-74,oy+13), "Resolve", font=FONT_XS, fill=TEXT)
        rect(d,[W-44,oy+8,W-20,oy+28], RED,4)
        d.text((W-40,oy+13), "Del", font=FONT_XS, fill=TEXT)
    img.save(f"{OUT}/04_alerts.png")
    print("Saved 04_alerts.png")


# 5. Analyze
def make_analyze():
    img = Image.new('RGB', (W,H), BG)
    d = ImageDraw.Draw(img)
    sidebar(d,3)
    topbar(d,"Traffic Analysis")
    mx=SIDEBAR_W+16
    rect(d,[mx,62,W//2-8,96], (248,81,73,30),6,(248,81,73,100))
    d.text((mx+20,70), "⚠  ALERT — Prediction: DoS Attack  |  Confidence: 91.2%  |  Severity: High  |  Model: Random Forest", font=FONT_S, fill=RED)
    lw=(W-mx-28)//2
    rect(d,[mx,104,mx+lw,H-16], CARD,8,BORDER)
    d.text((mx+14,114), "🔍 Feature Input", font=FONT_B, fill=TEXT)
    fields=[("ML Model","Random Forest"),("Duration (s)","0.0"),("Protocol","TCP"),("Service","HTTP"),("Source Bytes","48000"),("Dest Bytes","0"),("Land","No"),("Wrong Fragment","0"),("Urgent","0"),("Hot Indicators","0")]
    for i,(lbl,val) in enumerate(fields):
        oy=136+i*38
        d.text((mx+14,oy), lbl, font=FONT_XS, fill=MUTED)
        rect(d,[mx+14,oy+14,mx+lw-14,oy+30], (28,35,46),4,BORDER)
        d.text((mx+22,oy+18), val, font=FONT_XS, fill=TEXT)
    rect(d,[mx+14,H-50,mx+lw-14,H-26], ACCENT,6)
    d.text((mx+lw//2-30,H-44), "🔍 Analyse Traffic", font=FONT_B, fill=TEXT)
    rect(d,[mx+lw+16,104,W-16,H-16], CARD,8,BORDER)
    d.text((mx+lw+30,114), "📊 Model Comparison", font=FONT_B, fill=TEXT)
    models=[("Random Forest","97.8","96.4","97.1","97.0"),("Decision Tree","94.2","93.1","93.8","93.4"),("K-Nearest Neighbours","95.6","94.8","95.3","95.0"),("Naive Bayes","88.3","87.6","88.1","87.8")]
    for i,(mname,acc,prec,rec,f1) in enumerate(models):
        oy=138+i*110
        rect(d,[mx+lw+30,oy,W-30,oy+98], (28,35,46),6,BORDER)
        d.text((mx+lw+44,oy+10), mname, font=FONT_B, fill=TEXT)
        for j,(metric,val) in enumerate([("Accuracy",acc),("Precision",prec),("Recall",rec),("F1",f1)]):
            my=oy+28+j*16
            d.text((mx+lw+44,my), metric, font=FONT_XS, fill=MUTED)
            bw=int(float(val)*1.1)
            rect(d,[mx+lw+120,my+1,mx+lw+120+bw,my+9], ACCENT,4)
            d.text((mx+lw+228,my), f"{val}%", font=FONT_XS, fill=ACCENT)
    img.save(f"{OUT}/05_analyze.png")
    print("Saved 05_analyze.png")


# 6. Reports
def make_reports():
    img = Image.new('RGB', (W,H), BG)
    d = ImageDraw.Draw(img)
    sidebar(d,4)
    topbar(d,"Security Reports")
    mx=SIDEBAR_W+16
    sw=(W-mx-64)//3
    for x,v,l,col in [(mx,2841,"Total Connections",TEXT),(mx+sw+16,874,"Attacks Detected",RED),(mx+sw*2+32,1967,"Normal Traffic",GREEN)]:
        rect(d,[x,62,x+sw,118], CARD,8,BORDER)
        d.text((x+sw//2-12,70), str(v), font=FONT_T, fill=col)
        d.text((x+sw//2-36,98), l, font=FONT_XS, fill=MUTED)
    rw=(W-mx-28)//2
    rect(d,[mx,130,mx+rw,H-16], CARD,8,BORDER)
    d.text((mx+14,140), "🎯 Attack Type Breakdown", font=FONT_B, fill=TEXT)
    atypes=[("Normal",GREEN,45),("DoS",RED,30),("Probe",YELLOW,10),("R2L",(255,140,0),10),("U2R",(255,107,107),5)]
    for i,(lbl,col,pct) in enumerate(atypes):
        oy=164+i*64
        rect(d,[mx+14,oy,mx+28,oy+12], col,3)
        d.text((mx+36,oy), lbl, font=FONT_S, fill=TEXT)
        bw=int((rw-60)*pct/100)
        rect(d,[mx+14,oy+18,mx+14+bw,oy+26], col,3)
        d.text((mx+20+bw,oy+18), f"{pct}%", font=FONT_XS, fill=MUTED)
    rect(d,[mx+rw+16,130,W-16,H-16], CARD,8,BORDER)
    d.text((mx+rw+30,140), "🔥 Top Threat Sources", font=FONT_B, fill=TEXT)
    ips=[("203.0.113.45",142),("10.0.0.43",87),("198.51.100.2",64),("172.16.0.22",51),("192.0.2.88",38)]
    for i,(ip,cnt) in enumerate(ips):
        oy=165+i*64
        rect(d,[mx+rw+30,oy,W-30,oy+54], (28,35,46),6,BORDER)
        d.text((mx+rw+44,oy+10), ip, font=FONT_B, fill=RED)
        d.text((mx+rw+44,oy+26), f"{cnt} attacks", font=FONT_XS, fill=MUTED)
        bw=int(160*cnt/142)
        rect(d,[W-190,oy+18,W-190+bw,oy+28], RED,4)
    img.save(f"{OUT}/06_reports.png")
    print("Saved 06_reports.png")


# 7. Settings
def make_settings():
    img = Image.new('RGB', (W,H), BG)
    d = ImageDraw.Draw(img)
    sidebar(d,5)
    topbar(d,"System Settings")
    mx=SIDEBAR_W+16
    lw=(W-mx-28)//2
    rect(d,[mx,62,mx+lw,380], CARD,8,BORDER)
    d.text((mx+14,72), "🎛️ Detection Parameters", font=FONT_B, fill=TEXT)
    params=[("Active ML Model","Random Forest"),("Alert Threshold","75%"),("Monitor Interval","5 sec"),("Log Retention","30 days"),("Email Alerts","Enabled")]
    for i,(lbl,val) in enumerate(params):
        oy=98+i*52
        d.text((mx+14,oy), lbl, font=FONT_XS, fill=MUTED)
        rect(d,[mx+14,oy+14,mx+lw-14,oy+32], (28,35,46),4,BORDER)
        d.text((mx+22,oy+19), val, font=FONT_S, fill=TEXT)
    rect(d,[mx+lw+16,62,W-16,380], CARD,8,BORDER)
    d.text((mx+lw+30,72), "👥 System Users", font=FONT_B, fill=TEXT)
    for i,h in enumerate(["Username","Email","Role","Last Login"]):
        d.text((mx+lw+30+i*130,96), h, font=FONT_XS, fill=MUTED)
    d.rectangle([mx+lw+16,110,W-16,111], fill=BORDER)
    users=[("admin","admin@nids.local","Admin","26 Jun 14:22"),("analyst","analyst@nids.local","Analyst","25 Jun 09:10")]
    for j,row in enumerate(users):
        oy=116+j*44
        if j==0: d.rectangle([mx+lw+16,oy,W-16,oy+43], fill=(17,23,31))
        for i,cell in enumerate(row):
            d.text((mx+lw+30+i*130,oy+14), cell, font=FONT_XS, fill=(ACCENT if i==2 and cell=="Admin" else (GREEN if i==2 else TEXT)))
    rect(d,[mx,394,W-16,H-60], CARD,8,BORDER)
    d.text((mx+14,404), "ℹ️ System Information", font=FONT_B, fill=TEXT)
    for i,(lbl,val) in enumerate([("System","NIDS v1.0"),("Framework","Flask 3.0"),("Database","SQLite"),("ML Library","scikit-learn 1.5")]):
        x2=mx+20+i*(W-mx-40)//4
        rect(d,[x2,426,x2+(W-mx-60)//4,H-70], (28,35,46),6,BORDER)
        d.text((x2+10,436), lbl, font=FONT_XS, fill=MUTED)
        d.text((x2+10,452), val, font=FONT_S, fill=TEXT)
    rect(d,[mx,H-54,mx+140,H-26], ACCENT,6)
    d.text((mx+30,H-46), "💾 Save Settings", font=FONT_S, fill=TEXT)
    rect(d,[mx+148,H-54,mx+280,H-26], (28,35,46),6,BORDER)
    d.text((mx+178,H-46), "↺ Reset", font=FONT_S, fill=MUTED)
    img.save(f"{OUT}/07_settings.png")
    print("Saved 07_settings.png")


if __name__ == '__main__':
    make_login()
    make_dashboard()
    make_monitor()
    make_alerts()
    make_analyze()
    make_reports()
    make_settings()
    print(f"\nAll 7 screenshots saved to: {OUT}")
