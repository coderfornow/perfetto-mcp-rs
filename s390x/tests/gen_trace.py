import struct, sys
def varint(n):
    n &= (1<<64)-1; out=b''
    while True:
        b=n&0x7f; n>>=7
        if n: out+=bytes([b|0x80])
        else: return out+bytes([b])
def key(f,wt): return varint((f<<3)|wt)
def vi(f,n): return key(f,0)+varint(n)
def ld(f,b):
    if isinstance(b,str): b=b.encode()
    return key(f,2)+varint(len(b))+b
def dbl(f,x): return key(f,1)+struct.pack('<d',x)
def f64(f,x): return key(f,1)+struct.pack('<Q',x)
SEQ=7
pk=[]
def packet(body, ts=None, flags=2):
    b=b''
    if ts is not None: b+=vi(8,ts)
    b+=vi(10,SEQ)+vi(13,flags)+body
    pk.append(ld(1,b))
# tracks: 2 processes, 3 threads, 2 counters
pk_first=True
def td(uuid, extra): packet(ld(60, vi(1,uuid)+extra), flags=1 if not pk else 2)
td(100, ld(3, vi(1,4242)+ld(6,'zproc-alpha')))
td(101, vi(5,100)+ld(4, vi(1,4242)+vi(2,4243)+ld(5,'worker-1')))
td(102, vi(5,100)+ld(4, vi(1,4242)+vi(2,4244)+ld(5,'worker-2')))
td(200, ld(3, vi(1,77777)+ld(6,'zproc-beta')))
td(201, vi(5,200)+ld(4, vi(1,77777)+vi(2,77778)+ld(5,'main')))
td(300, vi(5,100)+ld(2,'mem_bytes')+ld(8,b''))
td(301, vi(5,200)+ld(2,'temp_c')+ld(8,b''))
def ev(ts,typ,track,name=None,extra=b''):
    b=vi(9,typ)+vi(11,track)
    if name: b+=ld(23,name)
    packet(ld(11,b+extra), ts=ts)
T0=1_700_000_000_123_456_789
big=(1<<40)+12345
for i in range(50):
    t=T0+i*1_000_000
    tr=[101,102,201][i%3]
    ann=ld(4, ld(10,'iter')+vi(4,i)) + ld(4, ld(10,'ratio')+dbl(5,i/7.0)) + ld(4, ld(10,'big')+vi(4,big*i)) + ld(4, ld(10,'neg')+vi(4,-i*1000))
    ev(t,1,tr,f'outer_{i%5}',ld(22,'zcat')+ann)
    ev(t+100_000,1,tr,'inner')
    ev(t+300_000+i,2,tr)
    ev(t+700_000+i*3,2,tr)
    ev(t+800_000,3,tr,'tick')
    ev(t,4,300,extra=vi(30, 1_000_000_000 + i*4096*1024*1024))
    ev(t,4,301,extra=dbl(44, 36.6 + i*0.125 - (i%4)*1e-3))
open(sys.argv[1],'wb').write(b''.join(pk))
print(len(pk),'packets')
