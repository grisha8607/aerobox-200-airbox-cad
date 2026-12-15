"""Generate the Russian technical overview from verified design outputs."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
import json
p=Path(__file__).resolve().parent
r=json.loads((p/'verification.json').read_text())
pdfmetrics.registerFont(TTFont('D','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DB','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
c=Canvas(str(p/'AeroBox-Assembly-Sheet.pdf'),pagesize=(990,700))
c.setTitle('AeroBox 200 — проект корпуса воздушного фильтра')
dark='#162d3c'; teal='#007b79'; gray='#435a6a'
def fill(h):c.setFillColor(HexColor(h))
def tx(x,y,v,size=13,font='D',color=dark):
    fill(color);c.setFont(font,size);c.drawString(x,y,v)
def rect(x,y,w,h,color,rr=0):
    fill(color);c.roundRect(x,y,w,h,rr,stroke=0,fill=1)
def line(a,b,x,y,color=gray):
    c.setStrokeColor(HexColor(color));c.setLineWidth(.9);c.line(a,b,x,y)
def dline(a,b,x,y):
    from math import atan2, cos,sin
    th=atan2(y-b,x-a)
    line(a,b,x,y,teal)
    for X,Y,T in [(a,b,th),(x,y,th+3.14159265)]:
        line(X,Y,X+6*cos(T+.48),Y+6*sin(T+.48),teal);line(X,Y,X+6*cos(T-.48),Y+6*sin(T-.48),teal)
def rule(y):line(45,y,945,y,'#b3c3cf')
rect(0,0,990,700,'#f5f8fa')
rect(0,609,990,91,dark)
tx(44,667,'ASSEMBLY STUDY   /   02',12,'DB','#8ed8ca')
tx(44,628,'AeroBox 200',30,'DB','#ffffff')
tx(430,644,'Корпус воздушного фильтра · концепт',19,'DB','#ffffff')
tx(430,622,'Размеры в мм  |  Отображение условное',12,'D','#b9ccd8')
tx(45,570,'Собранный корпус · вид сбоку',17,'DB')
baseX,baseY,sc=263,350,1.30
def R(X,Z,W,H,col,rr=0): rect(baseX+X*sc,baseY+Z*sc,W*sc,H*sc,col,rr)
R(-103,0,206,54,'#425561',8)
R(-103,54,206,56,'#14718a',8)
R(-138,3,38,48,'#425561',4)
R(100,58,48,60,'#14718a',5)
R(-110,48,220,12,'#273b48',2)
R(-72,109,144,4,'#14718a',2)
xx=baseX-138*sc; xe=baseX+148*sc
line(xx,baseY-3,xx,baseY-44);line(xe,baseY-3,xe,baseY-44);dline(xx,baseY-36,xe,baseY-36)
tx(221,baseY-28,'286',14,'DB',teal)
tx(50,baseY+91,'Вход',12,'DB');tx(50,baseY+75,'Ø41 внутри',11)
tx(392,baseY+167,'Выход Ø53',12,'DB')
tx(168,baseY+28,'Нижняя камера',11,'D','#ffffff')
tx(262,baseY+88,'Верхняя камера',11,'D','#ffffff')
tx(548,570,'Комплект деталей',17,'DB')
dims=r['assembly_bounds_mm']
entries=[('01','Нижний корпус','Буртик входа, ложе уплотнения, монтажные уши'),
('02','Крышка','Выходной патрубок и четыре упора кассеты'),
('03','Уплотнение','Периметр 199,6 × 139,6; толщина 3'),
('04–05','Фильтрующая кассета','192 × 132 × 22; 28 упрощённых складок'),
('06–07','Крепёж','4 винта и 4 втулки, без витков резьбы')]
for i,(no,label,desc) in enumerate(entries):
    y=532-i*40
    tx(548,y,no,12,'DB',teal);tx(601,y,label,13,'DB');tx(601,y-16,desc,10)
rule(291)
tx(45,262,'Габариты и стыковки',15,'DB')
tx(45,237,f'Сборка: {dims[0]:g} × {dims[1]:g} × {dims[2]:g} мм'.replace('.',','))
tx(45,215,'Фланец 220 × 160; крепёж по сетке 202 × 142.')
tx(45,193,'Уплотнение опирается на ступеньку нижнего корпуса.')
tx(45,171,'Кассета опирается на уплотнение и удерживается крышкой.')
tx(548,262,'Что проверено',15,'DB')
tx(548,237,f"{r['count']} твёрдых тел; {r['checks']['pairwise_tests']} попарных проверок.")
tx(548,215,'В собранном положении объёмных пересечений нет.')
tx(548,193,'Повторный импорт STEP: все тела читаются.')
tx(548,171,'Ход сборки, прочность и герметичность не испытаны.')
rect(45,48,900,90,'#e5edf1',9)
tx(60,111,'Материалы задуманы, а не сертифицированы',13,'DB')
tx(60,89,'Корпус: алюминий 6061‑T6. Уплотнение: силикон. Материалы кассеты и крепежа условные.',11)
tx(60,68,'Портфолио: не рабочий чертёж и не деталь, проверенная для установки на автомобиль.',11)
c.showPage();c.save()
