from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from src.panels import *
AX['Pair']=paired_panels();AX['Fig5']=input_panels()
f=figure(217)
for j in range(2):
 a=move('Pair',j,f,30+85*j,15,67,103,'FigS7'+str(j));letter(f,2+96*j,2,'ab'[j],True)
figlegend(f,[Line2D([],[],ls='',marker=mk,color=c,ms=3,label=f'≤{g} days') for g,c,mk in [(3,'#0072B2','o'),(5,'#CC6677','s'),(10,'#009E73','^')]],30,2,ncol=3)
letter(f,2,137,'c',True);move('Fig5',5,f,35,145,145,57,'FigS7c learning')
save_figure(f,'FigS7')
