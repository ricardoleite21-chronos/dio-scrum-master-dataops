"""Render a static executive portfolio preview using the validated metrics."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from src.model import ROOT, load_data, sprint_metrics, sprint_series, ops_metrics, backlog_status


def main():
    d=load_data()
    m=[sprint_metrics(d,s["id"]) for s in d["sprints"]]
    ops=ops_metrics(d["runs"])
    series=sprint_series(d,"S2")
    states=backlog_status(d)
    bg="#F4F7FA"
    ink="#142D47"
    teal="#087E89"
    blue="#8599AD"
    orange="#CC9146"
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.spines.top":False,"axes.spines.right":False})
    fig=plt.figure(figsize=(13.6,7.6),facecolor=bg)
    fig.text(.06,.925,"Agile DataOps Command Center",fontsize=25,weight="bold",color=ink)
    fig.text(.06,.878,"Gestão de entrega e operação | Simulação independente da formação DIO",fontsize=12,color="#52677B")
    for x,v,l in [(.06,str(len(m)),"Sprints simuladas"),(.295,f"{sum(i['state']=='Done' for i in states)} / {len(states)}","PBIs concluídos"),(.53,str(sum(v["completed_points"] for v in m)),"Pontos concluídos"),(.765,str(ops["runs"]),"Execuções sintéticas")]:
        fig.text(x,.79,v,fontsize=28,weight="bold",color=teal)
        fig.text(x,.745,l,fontsize=11,color=ink)
    a=fig.add_axes([.075,.435,.39,.235],facecolor=bg)
    x=range(3)
    a.bar([i-.17 for i in x],[v["initial_points"] for v in m],.34,label="Plano inicial",color=blue)
    a.bar([i+.17 for i in x],[v["completed_points"] for v in m],.34,label="Concluído",color=teal)
    for i,v in enumerate(m):
        a.text(i+.17,v["completed_points"]+.35,str(v["completed_points"]),ha="center",color=ink,weight="bold")
    a.set_xticks(list(x),["S1","S2","S3"]);a.set_ylim(0,25);a.set_ylabel("Story points")
    a.set_title("Entregas por Sprint",loc="left",weight="bold",color=ink)
    a.legend(loc="upper left",frameon=False,ncols=2,fontsize=9)
    a.grid(axis="y",alpha=.15)
    b=fig.add_axes([.57,.435,.375,.235],facecolor=bg)
    days=[p["day"] for p in series]
    b.step(days,[p["scope"] for p in series],where="post",label="Escopo",color=blue,linewidth=2.5)
    b.step(days,[p["done"] for p in series],where="post",label="Concluído",color=teal,linewidth=2.5)
    b.axvline(5,color=orange,linestyle="--",alpha=.7)
    b.text(5.2,15.2,"+3 pontos",fontsize=9,color="#805A23")
    b.set_xticks(range(0,11,2));b.set_ylim(0,25);b.set_xlabel("Dia útil");b.set_ylabel("Story points")
    b.set_title("Burnup · S2",loc="left",weight="bold",color=ink);b.legend(loc="upper left",frameon=False,fontsize=9);b.grid(alpha=.15)
    c=fig.add_axes([.075,.115,.39,.21],facecolor=bg)
    ratios=[ops_metrics([r for r in d["runs"] if r["sprint"]==s["id"]]) for s in d["sprints"]]
    c.bar(x,[v["sla_pct"] for v in ratios],.56,color=teal)
    for i,v in enumerate(ratios):
        c.text(i,v["sla_pct"]+2,f"{v['sla_pct']:.1f}%".replace(".",","),ha="center",color=ink,weight="bold")
    c.set_xticks(list(x),["S1","S2","S3"]);c.set_ylim(0,100);c.set_ylabel("% das execuções elegíveis")
    c.set_title("Cumprimento do SLA",loc="left",weight="bold",color=ink);c.grid(axis="y",alpha=.15)
    e=fig.add_axes([.57,.115,.375,.21],facecolor=bg)
    names=["Sucesso","Falha","Cancelamento"]
    vals=[ops["succeeded"],ops["failed"],ops["cancelled"]]
    e.barh(names[::-1],vals[::-1],color=[blue,orange,teal],height=.55)
    for i,v in enumerate(vals[::-1]):
        e.text(v+2,i,str(v),va="center",color=ink,weight="bold")
    e.set_xlim(0,180);e.set_xlabel("Execuções (contagem)");e.set_title("Estado das execuções",loc="left",weight="bold",color=ink)
    e.grid(axis="x",alpha=.15)
    fig.text(.06,.032,"Dados simulados · Story points não são meta de produtividade · SLA e sucesso excluem cancelamentos",fontsize=10,color="#52677B")
    path=ROOT/"docs/assets/visao-executiva.png"
    fig.savefig(path,dpi=150,facecolor=bg)
    plt.close(fig)
    print("PASS: static executive preview generated from validated synthetic data.")


if __name__=="__main__":
    main()
