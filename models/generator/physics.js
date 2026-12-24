// Single rectangular coil in a uniform field B along +x, turning about z.
// theta is the angle between the coil's normal n = (cos, sin, 0) and B.
// Positive current circulates by the right-hand rule about n. Side 1 sits at u = (sin, -cos, 0).
export const AREA=.02,RC=2,KV=.02; // coil area m2, coil resistance ohm, moment of inertia kg m2
export const flux=(B,th)=>B*AREA*Math.cos(th);
export const emf=(n,B,w,th)=>n*B*AREA*w*Math.sin(th);
export const commutate=th=>Math.sin(th)>=0?1:-1;
// permanent-magnet motor, one step. Supply Vs through the commutator, R in series, drag b*w plus fixed load T
export function motorStep(s,Vs,n,B,load,dt){
  const c=commutate(s.th),k=n*B*AREA*Math.abs(Math.sin(s.th)),back=k*s.w,I=(Vs-back)/RC;
  const drive=k*I,drag=.004*s.w+load*Math.tanh(s.w*4);s.w+=(drive-drag)/KV*dt;s.th+=s.w*dt;
  s.I=-c*I;s.back=back;s.Is=I;s.T=drive;return s;
}
