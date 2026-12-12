from south import *

def place():
    path=root/'library/residents.blend'
    actors=contents(path)
    print('Resident collections',actors.keys(),flush=True)
    for x,datum,n,dx,dy in [(0,.84,'Chau',.015,1.054),(1,.84,'Wai',-.033,1.06),(2,.84,'Yan',.094,1.06)]:
        name,cx,cy,a,k=shops[x]
        ob=instance(actors['WK_'+n],n+' / '+name,cactors,cx+cos(a)*dx-sin(a)*dy,cy+sin(a)*dx+cos(a)*dy,.0275,a)
        scale=.8815/datum
        ob.scale=(scale,)*3
    instance(actors['WK_Lam'],'Laundry by the tank',cactors,-6.552,-14.17,8.36,-pi*.247)
    instance(actors['WK_Ming'],'Talking across the lane',cactors,.717,11.18,.001,-1.53)
