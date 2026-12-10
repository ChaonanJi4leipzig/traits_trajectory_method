from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from src.panels import *
AX['Alltrait']=alltrait_panels();AX['Fig3']=reference_panels()
f=figure(230);figlegend(f,model_handles(),30,2,ncol=4)
for j in range(4):
 move('Alltrait',j,f,28+41*j,19,35,81,'FigS8'+str(j));letter(f,19+41*j,10,'abcd'[j],True)
letter(f,2,114,'e',True);move('Fig3',0,f,28,133,53,78,'FigS8e variance shares')
figlegend(f,[Patch(fc=LEVEL_COLORS[k],label=n) for k,n in zip(['site','year','date','pixel'],['Between sites','Between years','Between dates','Within scenes'])],26,114,ncol=2)
letter(f,96,114,'f',True)
for j in range(2):
 a=move('Alltrait',4+j,f,119+36*j,133,29,78,'FigS8f retained overall accuracy');nolegend(a)
 if j:a.set_yticklabels([])
 else:a.set_yticklabels(['Mean20']+ORDER)
 a.set_xticks([0,.5,1]);a.set_xlabel('Overall R²' if j==0 else 'nRMSE')
figlegend(f,[Line2D([],[],ls='',marker='o',color=MC['MLP'],ms=3,label='MLP: held-out years'),Line2D([],[],ls='',marker='o',mfc=MC['MLP'],mec='#222222',ms=3,label='MLP: spatial blocks'),Line2D([],[],ls='',marker='+',color='#555555',ms=3,label='Pixel mean')],111,114,ncol=1)
save_figure(f,'FigS8')
