from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
D="/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV",D+"DejaVuSans.ttf")); pdfmetrics.registerFont(TTFont("DVB",D+"DejaVuSans-Bold.ttf"))
W,H=960,540
AZ=colors.HexColor("#1e1b4b"); CZ=colors.HexColor("#6b7280"); AC=colors.HexColor("#2563eb")
c=canvas.Canvas("apresentacao.pdf",pagesize=(W,H)); c.setTitle("Apresentação · Dashboard de Receita Hoteleira de Port Alder")
def topo(titulo,n):
    c.setFillColor(AZ); c.rect(0,H-78,W,78,fill=1,stroke=0)
    c.setFillColor(colors.white); c.setFont("DVB",25); c.drawString(36,H-48,titulo)
    c.setFont("DV",10); c.setFillColor(colors.HexColor("#c7d2fe")); c.drawRightString(W-30,H-26,f"{n}/3")
    c.setFillColor(CZ); c.setFont("DV",8.5); c.drawString(36,16,"Dados sintéticos (Nice Rooms, Kaggle, CC BY 4.0) · Port Alder é cidade fictícia · associação não é causa")
def texto(x,y,t,size=14,fonte="DV",cor=colors.HexColor("#111827"),larg=380,lead=None):
    lead=lead or size*1.35; c.setFont(fonte,size); c.setFillColor(cor)
    for ln in simpleSplit(t,fonte,size,larg): c.drawString(x,y,ln); y-=lead
    return y
def img(path,x,y,w):
    ir=ImageReader(path); iw,ih=ir.getSize(); h=w*ih/iw; c.drawImage(ir,x,y,w,h,mask="auto"); return h
def pont(x,y,itens,size=14,larg=380):
    for t in itens:
        c.setFillColor(AC); c.circle(x+4,y+size*0.32,3,fill=1,stroke=0)
        y=texto(x+16,y,t,size,larg=larg)-6
    return y
# ---- Slide 1
topo("1 · Para quem é e o que o painel resolve",1)
y=texto(36,H-108,"Público: a diretoria da associação de hoteleiros (14 hotéis), com drill-down por hotel.",14,"DVB",AZ,larg=410)
y=texto(36,y-12,"Três decisões que o painel apoia",13,"DVB",AC,larg=400)
pont(36,y-6,["Quem está acima ou abaixo dos concorrentes do mesmo tier? (RGI, mapa preço × ocupação)","O preço e as decisões semanais estão funcionando? (diária vs MARS, resultado da semana seguinte)","Que problema de experiência do hóspede pode pesar no resultado? (notas, cenários, ação recomendada)"],13,larg=395)
texto(36,150,"Como foi feito",13,"DVB",AC,larg=400)
texto(36,128,"Python resume 23 MB de dados em 106 KB (hotel × mês). O navegador recalcula ocupação, ADR e RevPAR a cada filtro, com Chart.js. Abre com duplo clique, sem instalar nada.",12,larg=400)
h=img("graficos/painel_visao_geral.png",470,H-110-(470*0+0)-330,455); c.setStrokeColor(colors.HexColor("#d1d5db")); c.rect(470,H-110-330,455,h,fill=0,stroke=1)
texto(470,H-110-330-14,"Demonstração ao vivo: filtro por tier → clicar num hotel → estado vazio (Lantern House + 'abaixo do comp set').",10.5,"DV",CZ,larg=455)
c.showPage()
# ---- Slide 2
topo("2 · Principal descoberta",2)
texto(36,H-108,"Os hotéis diferem no preço, e a nota dos hóspedes não explica a receita",17,"DVB",AZ,larg=880)
img("graficos/g3_quadrantes.png",30,40,520)
pont(575,H-160,["Só 6 de 14 hotéis estão acima dos concorrentes (RGI ≥ 100). O preço relativo varia de 77 a 138; a ocupação, de só 95 a 105.","Nota × receita: r = 0,22 no mercado, mas ≈ 0 dentro de cada tier e de cada hotel. É efeito do tier (luxo é caro e bem avaliado), não da nota.","Exemplo: o Northgate Inn tem 39% de avaliações 1–2★ e o RGI é 117.","Decisões de preço: melhor em 38% (aumentar) vs 38% (manter) vs 43% (reduzir); p = 0,66. Sem prova de efeito."],12.5,larg=345)
c.showPage()
# ---- Slide 3
topo("3 · Destaque do Diário de Campo",3)
texto(36,H-108,"\"Rodou sem erro\" não significa \"está certo\"",20,"DVB",AZ,larg=880)
texto(36,H-148,"O erro da IA",14,"DVB",AC); y=texto(36,H-170,"No gráfico de evolução, um evento que cruza a virada do ano (New Year Harbour) pintou o ano de 2028 inteiro de laranja. O código rodou sem nenhum erro.",13,larg=420)
texto(36,y-12,"Como foi pego e corrigido",14,"DVB",AC); y=texto(36,y-34,"Olhando a imagem gerada, e não só o status de execução. O critério passou de \"por ano\" para \"sequência contínua de noites\".",13,larg=420)
texto(36,y-12,"O que ficou",14,"DVB",AC); texto(36,y-34,"Conferir cada gráfico e cada número do texto contra a saída. O mesmo método achou imprecisões de texto e um bug de inicialização no painel antes da entrega.",13,larg=420)
c.setFillColor(colors.HexColor("#eef2ff")); c.roundRect(500,70,425,H-210,10,fill=1,stroke=0)
texto(520,H-172,"Aprendizado da explicação da IA",14,"DVB",AZ,larg=390)
texto(520,H-198,"Uma correlação pode sumir quando se separa por grupo (variável de confusão).",13,larg=385)
texto(520,H-250,"Onde apliquei:",13,"DVB",AC,larg=385)
pont(520,H-274,["notebook 02: correlação geral × por tier × dentro do hotel","consulta SQL 7: bem avaliados, mas abaixo dos pares","Relatório Executivo: sem afirmar causalidade"],12.5,larg=370)
c.showPage(); c.save(); print("apresentacao.pdf ok")
