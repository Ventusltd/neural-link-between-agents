# ST-4 (SEE-1): bearings and distances from the owner's Drone View pose to GridAtlas atlas-v9 substation rows, and their OS 5 km tiles.
# WGS84 -> OSGB36 by the OS 7-parameter Helmert, then the OS Transverse Mercator: good to a few metres (row 530 lands 2 m from the manifest origin).
# Usage: python3 -I rows.py <atlas-v9 grid_substations.geojson> ROW [ROW...]
import json, math, sys
d = json.load(open(sys.argv[1]))
F = d['features']
# OS GB: approximate WGS84 -> OSGB36 Helmert + TM projection (good to ~5 m; enough for 5 km tile membership)
def wgs84_to_bng(lat, lon):
    a,b = 6378137.0, 6356752.3142
    e2 = 1-(b*b)/(a*a)
    phi, lam = math.radians(lat), math.radians(lon)
    nu = a/math.sqrt(1-e2*math.sin(phi)**2)
    x = nu*math.cos(phi)*math.cos(lam); y = nu*math.cos(phi)*math.sin(lam); z = (1-e2)*nu*math.sin(phi)
    tx,ty,tz = -446.448,125.157,-542.060; s=20.4894e-6
    rx,ry,rz = [math.radians(v/3600) for v in (-0.1502,-0.2470,-0.8421)]
    x2 = tx + (1+s)*x + (-rz)*y + (ry)*z
    y2 = ty + (rz)*x + (1+s)*y + (-rx)*z
    z2 = tz + (-ry)*x + (rx)*y + (1+s)*z
    a,b = 6377563.396, 6356256.909
    e2 = 1-(b*b)/(a*a)
    p = math.hypot(x2,y2); phi = math.atan2(z2, p*(1-e2))
    for _ in range(10):
        nu = a/math.sqrt(1-e2*math.sin(phi)**2); phi = math.atan2(z2+e2*nu*math.sin(phi), p)
    lam = math.atan2(y2,x2)
    F0=0.9996012717; phi0=math.radians(49); lam0=math.radians(-2); N0=-100000; E0=400000
    n=(a-b)/(a+b); nu=a*F0/math.sqrt(1-e2*math.sin(phi)**2); rho=a*F0*(1-e2)/(1-e2*math.sin(phi)**2)**1.5; eta2=nu/rho-1
    M=b*F0*((1+n+1.25*n*n+1.25*n**3)*(phi-phi0)-(3*n+3*n*n+21/8*n**3)*math.sin(phi-phi0)*math.cos(phi+phi0)+(15/8*n*n+15/8*n**3)*math.sin(2*(phi-phi0))*math.cos(2*(phi+phi0))-35/24*n**3*math.sin(3*(phi-phi0))*math.cos(3*(phi+phi0)))
    I=M+N0; II=nu/2*math.sin(phi)*math.cos(phi); III=nu/24*math.sin(phi)*math.cos(phi)**3*(5-math.tan(phi)**2+9*eta2); IIIA=nu/720*math.sin(phi)*math.cos(phi)**5*(61-58*math.tan(phi)**2+math.tan(phi)**4)
    IV=nu*math.cos(phi); V=nu/6*math.cos(phi)**3*(nu/rho-math.tan(phi)**2); VI=nu/120*math.cos(phi)**5*(5-18*math.tan(phi)**2+math.tan(phi)**4+14*eta2-58*math.tan(phi)**2*eta2)
    dl=lam-lam0
    N=I+II*dl**2+III*dl**4+IIIA*dl**6; E=E0+IV*dl+V*dl**3+VI*dl**5
    return E,N
def tile5(E,N):
    e100,n100=int(E//100000),int(N//100000)
    # 100 km square letters (OS National Grid, A-Z without I)
    l1i = (19 - n100) // 5 * 5 + (e100 + 10) // 5
    l2i = (19 - n100) * 5 % 25 + e100 % 5
    L='ABCDEFGHJKLMNOPQRSTUVWXYZ'
    sq=L[l1i]+L[l2i]
    ek=int(E%100000//10000); nk=int(N%100000//10000)
    q=('n' if N%10000>=5000 else 's')+('e' if E%10000>=5000 else 'w')
    return f"{sq}{ek}{nk}{q}"
cam=(53.57809,-1.08390)
cE,cN=wgs84_to_bng(*cam)
print('camera', round(cE),round(cN), tile5(cE,cN))
for i in map(int, sys.argv[2:]):
    f=F[i]; lon,lat=f['geometry']['coordinates'][:2]; p=f['properties']
    E,N=wgs84_to_bng(lat,lon)
    dx,dy=E-cE,N-cN; brg=(math.degrees(math.atan2(dx,dy))+360)%360; dist=math.hypot(dx,dy)
    print(i, round(lat,6), round(lon,6), round(E),round(N), tile5(E,N), {k:p.get(k) for k in ('name','voltage','operator')}, 'from camera: %.0f m bearing %.0f' % (dist,brg))
