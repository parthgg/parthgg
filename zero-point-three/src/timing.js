// The film is written in "story time" (t). This maps real seconds (T) to story time, so pauses for reading
// can be added without touching the shots. [story, real]. audio/sound.py reads the same table.
export const MAP=[[0,0],[1.2,1.4],[1.5,2],[2.5,3],[3.35,4.3],[4.9,6],[7.5,9],[8.5,10],[10.4,12.5],[10.92,13.5],[11.4,14],[13.3,16],[13.72,16.42],[13.96,16.96],[14,17],[14.32,17.32],[14.33,17.83],[14.63,18.13],[14.83,18.83],[15.13,19.13],[15.33,20.33],[15.63,20.63],[15.98,25],[16.75,25.9],[17.5,27],[19,29],[19.45,29.5],[19.72,30],[20.95,31.4],[21.5,32.6],[22.3,33.5],[22.55,33.8],[24.45,36.2],[24.55,36.7],[24.82,37],[27.72,39.9]];
export const DUR=39.9,SHIP=20.5;
export const film=T=>{let i=0;while(i<MAP.length-2&&T>=MAP[i+1][1]-1e-9)i++;const[a,A]=MAP[i],[b,B]=MAP[i+1];return a+(b-a)*Math.min(1,Math.max(0,(T-A)/(B-A)))};
