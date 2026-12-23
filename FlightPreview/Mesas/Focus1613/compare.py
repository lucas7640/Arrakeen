# Pictures against pictures. Runs with Blender's own Python.
# compare.py noise A.exr [B.exr ...]              how grainy the raw render is before denoising, and how many samples were used
# compare.py diff A.png B.png [OUT.jpg [x y w h]] differences in 8-bit steps, and a before / after / difference x8 strip
import sys,numpy as np,OpenImageIO as oiio
def read(p):
    i=oiio.ImageInput.open(p);k=0;A=[];n=[]
    while i.seek_subimage(k,0):s=i.spec();A.append(np.asarray(i.read_image(k,0,0,s.nchannels,oiio.FLOAT)).reshape(s.height,s.width,s.nchannels));n+=list(s.channelnames);k+=1
    i.close();return np.concatenate(A,2),n
def blur(a,k):
    c=np.cumsum(np.cumsum(np.pad(a,((k+1,k),(k+1,k))+((0,0),)*(a.ndim-2),'edge'),0,dtype='f8'),1);n=2*k+1;return ((c[n:,n:]-c[:-n,n:]-c[n:,:-n]+c[:-n,:-n])/n**2).astype('f4')
def ssim(a,b):
    x,y=a.mean(2),b.mean(2);mx,my=blur(x,3),blur(y,3);vx,vy,c=blur(x*x,3)-mx*mx,blur(y*y,3)-my*my,blur(x*y,3)-mx*my
    return ((2*mx*my+6.5)*(2*c+58.5)/((mx*mx+my*my+6.5)*(vx+vy+58.5)))
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='noise':
        for p in a[1:]:
            X,n=read(p);g=lambda t:[next(i for i,q in enumerate(n) if q=='ViewLayer.'+t+'.'+c) for c in 'RGB']
            N=X[:,:,g('Noisy Image')];C=X[:,:,g('Combined')];disp=lambda v:np.clip(v,0,None)**(1/2.2)
            e=(disp(N)-disp(blur(N,2))).std();r=np.abs(disp(N)-disp(C)).mean(2)*255;i=[k for k,q in enumerate(n) if 'Sample Count' in q];sc=X[:,:,i[0]] if i else None
            print('NOISE',p.split('\\')[-1],'grain mean %.2f, 95th %.2f of 255'%(r.mean(),np.percentile(r,95)),'samples mean %s'%(round(float(sc.mean()),3) if sc is not None else '?'))
    else:
        A,B=read(a[1])[0][:,:,:3]*255,read(a[2])[0][:,:,:3]*255;d=np.abs(A-B).max(2);q=ssim(A,B);print('DIFF',a[2].split('\\')[-1],'mean %.2f 99th %.1f max %.0f of 255 | over 3 steps %.2f%% | SSIM mean %.4f lowest 1%% %.3f'%(d.mean(),np.percentile(d,99),d.max(),(d>3).mean()*100,q.mean(),np.percentile(q,1)))
        if len(a)>3:
            if len(a)>4:x,y,w,h=map(int,a[4:8]);A,B=A[y:y+h,x:x+w],B[y:y+h,x:x+w]
            o=np.clip(np.concatenate([A,B,np.abs(A-B)*8],1 if A.shape[0]>=A.shape[1] or len(a)>4 else 0),0,255).astype('u1');s=oiio.ImageSpec(o.shape[1],o.shape[0],3,oiio.UINT8);s.attribute('CompressionQuality',90);w=oiio.ImageOutput.create(a[3]);w.open(a[3],s);w.write_image(o);w.close()
