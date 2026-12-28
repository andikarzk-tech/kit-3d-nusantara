"""teks gambar pembuka: python doni_ig_teks.py FOLDER_DEUTSCHEASY MASUK KELUAR"""
import sys,os;sys.path.insert(0,sys.argv[1]);import engine as e,cairocffi as cairo
A,B=sys.argv[2:4];os.makedirs(B,exist_ok=True);e.fon();K=e.rgb('ffc83a');P=(1,1,1);W,H=1080,1350
def buka(n):
    s=cairo.ImageSurface.create_from_png(f'{A}/{n}.png');t=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H);c=cairo.Context(t);c.set_source_surface(s);c.paint();return t,c
def lebar(c,s,u,f): e.pilih(c,f,u);return c.text_extents(s)[4]
def tulis(c,s,x,y,u,w,f=e.F1,g=16,tengah=True):
    if tengah: x=W/2-lebar(c,s,u,f)/2
    e.pilih(c,f,u);c.set_line_join(1);c.move_to(x,y);c.text_path(s);c.set_source_rgb(*e.TUA);c.set_line_width(g);c.stroke();c.move_to(x,y);c.set_source_rgb(*w);c.show_text(s)
def kotak(c,x,y,w,h,r,k,a=1):
    c.new_sub_path()
    for cx,cy,q in((x+w-r,y+r,-1.5708),(x+w-r,y+h-r,0),(x+r,y+h-r,1.5708),(x+r,y+r,3.1416)): c.arc(cx,cy,r,q,q+1.5708)
    c.close_path();c.set_source_rgba(*k,a);c.fill()
def daftar(c,D,y0,h,sela,w=500,x=48):
    for i,(a,b) in enumerate(D):
        y=y0+i*(h+sela);kotak(c,x,y+7,w,h,30,e.TUA,.35);kotak(c,x,y,w,h,30,e.rgb('fff8ea'));kotak(c,x+20,y+24,10,h-48,5,(e.rgb('26262b'),e.rgb('d8452f'),e.rgb('f2b01e'))[i%3])
        for s,u,f,k,yy in((a,50,e.F1,e.TUA,y+h*.46),(b,32,e.F2,e.ABU,y+h*.80)):
            while lebar(c,s,u,f)>w-76: u-=1
            e.pilih(c,f,u);c.move_to(x+50,yy);c.set_source_rgb(*k);c.show_text(s)
t,c=buka(1);tulis(c,'Hallo, aku Doni!',0,190,122,K,g=22);tulis(c,'Belajar bahasa Jerman',0,290,72,P);tulis(c,'dari nol, bareng aku',0,372,72,P)
kotak(c,150,1196,780,96,48,e.TUA,.92);e.pilih(c,e.F1,46);s='1 video tiap hari, jam 19.00 WIB';c.move_to(W/2-c.text_extents(s)[4]/2,1260);c.set_source_rgb(*P);c.show_text(s);t.write_to_png(B+'/1-kenalan-doni.png')
t,c=buka(2);tulis(c,'5 ucapan Jerman',0,170,116,K,g=22);tulis(c,'wajib hafal hari pertama',0,262,66,P)
daftar(c,[('Guten Morgen','Selamat pagi'),('Guten Tag','Selamat siang'),('Guten Abend','Selamat malam (menyapa)'),('Danke','Terima kasih'),('Tschüss','Dadah')],420,146,26);t.write_to_png(B+'/2-lima-ucapan.png')
t,c=buka(3);tulis(c,'Mulai dari mana?',0,170,116,K,g=22);tulis(c,'pilih seri yang kamu butuh',0,262,64,P)
daftar(c,[('Salah Kaprah','yang sering keliru'),('Siap Interview','kalimat wawancara kerja'),('Sehari di Jerman','kopi, kereta, belanja'),('Kata Ajaib','kata kecil, sering muncul'),('Pelafalan','bunyi yang bikin kaget')],420,146,26);t.write_to_png(B+'/3-mulai-dari-mana.png')
