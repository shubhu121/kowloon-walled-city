from core import *

def apartments(path):
    apartments=contents(path)
    for (x,y,z,a),key in zip(apartment_ports(),['Flat_A','Flat_B']):
        instance(apartments[key],key,cliving,x,y,z+.001,a)
