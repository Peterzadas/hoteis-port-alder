from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
D="/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV",D+"DejaVuSans.ttf")); pdfmetrics.registerFont(TTFont("DVB",D+"DejaVuSans-Bold.ttf")); pdfmetrics.registerFont(TTFont("DVI",D+"DejaVuSans-Oblique.ttf"))
pdfmetrics.registerFontFamily("DV",normal="DV",bold="DVB",italic="DVI",boldItalic="DVB")
AZ=colors.HexColor("#1e1b4b"); CZ=colors.HexColor("#6b7280")
B=ParagraphStyle("b",fontName="DV",fontSize=8.3,leading=11.2,spaceAfter=3)
H=ParagraphStyle("h",fontName="DVB",fontSize=10.5,leading=13,textColor=AZ,spaceBefore=5,spaceAfter=2)
T=ParagraphStyle("t",fontName="DVB",fontSize=15,leading=18,textColor=AZ)
S=ParagraphStyle("s",fontName="DV",fontSize=8,leading=10,textColor=CZ,spaceAfter=4)
R=ParagraphStyle("r",parent=B,fontName="DVB",backColor=colors.HexColor("#eef2ff"),borderPadding=(4,5,4,5),spaceBefore=2,spaceAfter=6,textColor=AZ)
L=ParagraphStyle("l",parent=B,leftIndent=9,bulletIndent=0,spaceAfter=1.5)
bl=lambda t: Paragraph(t,L,bulletText="•")
def rodape(c,doc):
    c.saveState(); c.setFont("DV",7); c.setFillColor(CZ)
    c.drawString(1.7*cm,1.0*cm,"Dados sintéticos (Nice Rooms, Kaggle, CC BY 4.0): Port Alder é fictícia. Resultados descrevem associações, não causas.")
    c.drawRightString(A4[0]-1.7*cm,1.0*cm,f"Página {doc.page}/2"); c.restoreState()
doc=SimpleDocTemplate("relatorio_executivo.pdf",pagesize=A4,leftMargin=1.7*cm,rightMargin=1.7*cm,topMargin=1.4*cm,bottomMargin=1.6*cm,title="Relatório Executivo · Hotéis de Port Alder",author="Projeto Integrador de Ciência de Dados")
W=A4[0]-3.4*cm
E=[]
E+= [Paragraph("Relatório Executivo · Hotéis de Port Alder",T), Paragraph("Para a diretoria da Associação de Hoteleiros · 14 hotéis · 04/01/2027 a 31/12/2028 · receita total de US$ 236,0 milhões (quartos + ancilares)",S)]
kp=[["Ocupação","ADR","RevPAR","Nota média","Avaliações 1–2★"],["70,7%","US$ 224","US$ 158","3,31","29,2%"]]
t=Table(kp,colWidths=[W/5]*5); t.setStyle(TableStyle([("FONT",(0,0),(-1,0),"DV",7.5),("TEXTCOLOR",(0,0),(-1,0),CZ),("FONT",(0,1),(-1,1),"DVB",13),("TEXTCOLOR",(0,1),(-1,1),AZ),("ALIGN",(0,0),(-1,-1),"CENTER"),("BOX",(0,0),(-1,-1),.6,colors.HexColor("#c7d2fe")),("INNERGRID",(0,0),(-1,-1),.3,colors.HexColor("#e5e7eb")),("BACKGROUND",(0,0),(-1,-1),colors.HexColor("#f8faff")),("TOPPADDING",(0,0),(-1,-1),3),("BOTTOMPADDING",(0,0),(-1,-1),4)]))
E+=[t,Spacer(1,3)]
# 1
E+=[Paragraph("1. Como estão os hotéis em relação aos concorrentes?",H),
 Paragraph("Metade do mercado fica abaixo dos pares, e a diferença está no preço, não na ocupação.",R),
 bl("<b>6 de 14 hotéis estão acima do grupo de concorrentes</b> (RGI ≥ 100): The Lantern House (138), Northgate Inn (117), Harborlight Suites (116), Marisol Bay Resort (112), Kestrel Park (109) e Alder &amp; Quay (104). Os <b>8 restantes ficam abaixo</b>, e o mais distante é <b>The Foxglove (RGI 76)</b>, seguido de Ridgeline Motor Inn (85) e Willowmere Lodge (87)."),
 bl("O índice de preço dos hotéis varia de <b>77 a 138</b> em relação aos pares; o de ocupação, de apenas <b>95 a 105</b>. Ou seja, <b>os hotéis diferem sobretudo no preço que praticam</b>."),
 bl("Entre tiers, o RevPAR vai de <b>US$ 58 (economy) a US$ 272 (luxury)</b> com ocupações parecidas (62% a 76%); por isso as comparações são feitas sempre dentro do tier."),
 Spacer(1,2),Image("graficos/g3_quadrantes.png",width=W*0.78,height=W*0.78*0.7,hAlign="CENTER"),
 Paragraph("Cada ponto é um hotel (média 2027–2028). Direita = cobra mais que os concorrentes; acima = ocupação maior. Seis hotéis estão em &quot;preço e ocupação abaixo&quot;.",S)]
# 2
E+=[Paragraph("2. As decisões de preço estão funcionando?",H),
 Paragraph("Os dados não permitem afirmar que sim, nem que não.",R),
 bl("Em <b>1.442 decisões semanais</b>, a semana seguinte foi melhor em <b>38,3% das vezes após aumentar</b> o preço, <b>37,6% após manter</b> e <b>42,9% após reduzir</b>. As diferenças são pequenas e um teste estatístico não detecta associação (p = 0,66)."),
 bl("Em relação ao <b>MARS</b> (diária adequada ao mercado), três hotéis ficam <b>na banda quase o tempo todo</b> (Paloma Court, Alder &amp; Quay, Seabright Grand: 96% a 99% das noites). Já <b>The Lantern House (+24%) e Harborlight Suites (+13%) praticam diária acima da banda MARS em todas as noites</b>, e <b>The Foxglove, 19% abaixo do MARS, fica abaixo da banda em todas as noites</b>. O Lantern House, mesmo caro, tem o melhor RGI (138); o Foxglove, barato, tem o pior (76): preço fora do MARS não significa, por si só, erro."),
 bl("<b>Cautela:</b> o resultado compara semanas consecutivas (a sazonalidade interfere) e cerca de 3% dos rótulos têm ruído proposital. Não é possível atribuir o resultado à decisão de preço.")]
# 3
E+=[Paragraph("3. O que as avaliações revelam e como se ligam ao resultado financeiro?",H),
 Paragraph("Os problemas são concretos e operacionais; a nota, porém, não explica a receita neste conjunto de dados.",R),
 bl("<b>55,8% das avaliações têm até 3 estrelas</b> e 29,2% têm 1 ou 2. <b>Sete hotéis passam de 30% de avaliações de 1–2★</b> (de Northgate Inn, 39%, a Paloma Court, 30%), concentrados em economy e midscale."),
 bl("Seis cenários de queixa operacional respondem por <b>52% das avaliações</b>. Os quatro piores, <b>cobrança (nota 1,63), limpeza (1,69), ruído (2,42) e condição do quarto (2,48)</b>, somam 4.546 avaliações (≈ 38%) e têm ação corretiva clara. Todas as avaliações de 1 a 3★ foram respondidas, contra 29% das de 4–5★."),
 bl("<b>Nota e receita:</b> a correlação entre nota semanal e RevPAR é fraca no mercado todo (r ≈ 0,22) e <b>praticamente nula dentro de cada tier e de cada hotel</b>. Ela vem de hotéis de luxo serem caros <i>e</i> bem avaliados. Exemplo: o <b>Northgate Inn tem a pior proporção de 1–2★ (39%) e, ainda assim, RGI 117</b>. Avaliações ruins não aparecem como freio de receita relativa nestes dados.")]
E+=[Spacer(1,3),Image("graficos/g5_cenarios.png",width=W*0.66,height=W*0.66*0.53,hAlign="CENTER"),Paragraph("Participação de cada assunto nas 12.077 avaliações (vermelho = cenários de queixa, verde = positivos, amarelo = mistos).",S)]
tab=[["Hotel","Tier","RGI","Diária vs MARS","% de 1–2★","Leitura"],
 ["The Lantern House","boutique","138,2","+23,9%","24,0%","Premium acima do MARS, com melhor RGI"],
 ["Northgate Inn","economy","117,5","+6,4%","39,1%","Pior % de 1–2★ e RGI alto"],
 ["Ridgeline Motor Inn","economy","85,3","−6,0%","36,4%","RGI baixo e muitas queixas"],
 ["Willowmere Lodge","upscale","87,1","−8,8%","32,5%","Abaixo do MARS e dos pares"],
 ["The Foxglove","boutique","76,0","−18,6%","29,9%","Mais barato e menos ocupado que os pares"]]
tt=Table(tab,colWidths=[3.3*cm,1.7*cm,1.2*cm,2.4*cm,1.9*cm,W-10.5*cm],repeatRows=1)
tt.setStyle(TableStyle([("FONT",(0,0),(-1,0),"DVB",7.3),("FONT",(0,1),(-1,-1),"DV",7.3),("BACKGROUND",(0,0),(-1,0),colors.HexColor("#eef2ff")),("TEXTCOLOR",(0,0),(-1,0),AZ),("GRID",(0,0),(-1,-1),.3,colors.HexColor("#d1d5db")),("ALIGN",(2,0),(4,-1),"RIGHT"),("TOPPADDING",(0,0),(-1,-1),2.5),("BOTTOMPADDING",(0,0),(-1,-1),2.5)]))
E+=[Paragraph("Hotéis em destaque",H),tt,Spacer(1,2),Paragraph("Valores 2027–2028 (RGI = média diária; diária vs MARS = média ADR ÷ média MARS − 1).",S)]
E+=[Paragraph("Próximos passos sugeridos",H),
 bl("<b>Investigar o preço do Foxglove</b> (RGI 76; −19% vs MARS) e a ocupação de Ridgeline e Willowmere (índice de ocupação 95 e 96)."),
 bl("<b>Atacar os quatro temas de queixa</b> (cobrança, limpeza, ruído, quarto) por serem frequentes e corrigíveis, mesmo sem prova de efeito financeiro."),
 bl("<b>Testar preços com desenho controlado</b> (por exemplo, comparar com hotéis semelhantes sem mudança) antes de concluir sobre o efeito das decisões.")]
E+=[Paragraph("Limitações",H),
 Paragraph("(1) Dados <b>sintéticos</b>: valem para a Port Alder simulada, não para o mercado real. (2) Análise <b>observacional</b> de 2 anos: associação não é causa. (3) Textos de avaliação gerados por modelos de frase. (4) O resultado das decisões de preço tem ruído proposital em ~3% dos rótulos. (5) Painel interativo com todos os filtros: <i>dashboard/index.html</i>.",B)]
doc.build(E,onFirstPage=rodape,onLaterPages=rodape)
import re
n=len(re.findall(rb"/Type\s*/Page[^s]",open("relatorio_executivo.pdf","rb").read())); print("páginas:",n)
