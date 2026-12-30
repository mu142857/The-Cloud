/* 动图压缩：和屏幕上那一格差不多的留透明，差不多的颜色可以借用，好让重复的串更长。stdin：宽 高 帧数 每帧百分秒 颜色数 透明号 容差（int32），调色板，逐帧的色号；stdout：gif */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int W,H,N,D,C,T,tol; static unsigned char pal[768], *want, *disp; static int dd[256][256];
static int first[4096], next_[4096]; static unsigned char sym[4096]; static int cnt, bits;
static unsigned char out[255]; static int on; static unsigned acc; static int an; static FILE *o;
static void put(int c){ acc|=(unsigned)c<<an; an+=bits; while(an>=8){ out[on++]=acc&255; acc>>=8; an-=8; if(on==255){ fputc(255,o); fwrite(out,1,255,o); on=0; } } }
static void clear_(int K){ for(int i=0;i<K;i++){ first[i]=-1; sym[i]=i; } cnt=K+2; }
static int ok(int s,int p){ int w=want[p]; return s==T ? dd[disp[p]][w]<=tol : dd[s][w]<=tol; }
static int best,blen,steps; static int *px,np; static unsigned char path[8192], bpath[8192];
static void dfs(int node,int i,int len){ if(len>blen){ blen=len; best=node; memcpy(bpath,path,len); } if(i>=np||len>8000||++steps>4000) return; for(int c=first[node];c>=0;c=next_[c]) if(ok(sym[c],px[i])){ path[len]=sym[c]; dfs(c,i+1,len+1); } }
static void u16(int v){ fputc(v&255,o); fputc(v>>8,o); }
int main(void){ int h[7]; o=stdout; if(fread(h,4,7,stdin)!=7) return 1; W=h[0];H=h[1];N=h[2];D=h[3];C=h[4];T=h[5];tol=h[6]; if(fread(pal,1,768,stdin)!=768) return 1;
 for(int a=0;a<C;a++)for(int b=0;b<C;b++){ int s=0; for(int k=0;k<3;k++){ int q=abs(pal[a*3+k]-pal[b*3+k]); if(q>s) s=q; } dd[a][b]=s; }
 want=malloc(W*H); disp=malloc(W*H); px=malloc(sizeof(int)*W*H); int cb=2; while((1<<cb)<C+1) cb++; int K=1<<cb;
 fwrite("GIF89a",1,6,o); u16(W); u16(H); fputc(0xF0|(cb-1),o); fputc(0,o); fputc(0,o); fwrite(pal,1,3*K,o); fwrite("\x21\xFF\x0BNETSCAPE2.0\x03\x01\0\0\0",1,19,o);
 for(int f=0;f<N;f++){ if(fread(want,1,W*H,stdin)!=(size_t)(W*H)) return 1; int x0=W,y0=H,x1=-1,y1=-1; if(!f){ x0=y0=0;x1=W-1;y1=H-1; } else for(int y=0;y<H;y++)for(int x=0;x<W;x++) if(dd[disp[y*W+x]][want[y*W+x]]>tol){ if(x<x0)x0=x; if(x>x1)x1=x; if(y<y0)y0=y; if(y>y1)y1=y; } if(x1<0){ x0=y0=x1=y1=0; }
  fwrite("\x21\xF9\x04",1,3,o); fputc(f?5:4,o); u16(D); fputc(f?T:0,o); fputc(0,o); fputc(0x2C,o); u16(x0);u16(y0);u16(x1-x0+1);u16(y1-y0+1); fputc(0,o); fputc(cb,o);
  np=0; for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++) px[np++]=y*W+x; int save=0; if(!f){ save=tol; tol=0; }
  on=0;acc=0;an=0;bits=cb+1; clear_(K); put(K); int i=0, prev=-1;
  while(i<np){ if(prev>=0&&cnt>=4096){ put(K); bits=cb+1; clear_(K); prev=-1; } int p=px[i], w=want[p], s=(f&&ok(T,p))?T:w; blen=0; best=-1; steps=0; path[0]=s; dfs(s,i+1,1); int b1=best,l1=blen; static unsigned char keep[8192]; memcpy(keep,bpath,l1);
   if(s==T){ blen=0; steps=0; path[0]=w; dfs(w,i+1,1); if(blen>l1){ b1=best; l1=blen; memcpy(keep,bpath,l1); } }
   for(int k=0;k<l1;k++) if(keep[k]!=T) disp[px[i+k]]=keep[k];
   if(prev>=0){ next_[cnt]=first[prev]; first[prev]=cnt; first[cnt]=-1; sym[cnt]=keep[0]; cnt++; if(cnt-1==(1<<bits)&&bits<12) bits++; }
   put(b1); i+=l1; prev=b1; }
  put(K+1); if(an){ out[on++]=acc&255; } if(on){ fputc(on,o); fwrite(out,1,on,o); } fputc(0,o); if(!f) tol=save; }
 fputc(0x3B,o); return 0; }
