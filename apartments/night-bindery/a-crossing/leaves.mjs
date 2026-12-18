// The words run from the respective covers inward. Each small score
// is written in its reader's direction. Two bars of six, pulse at 0 and 6.
// The last note of a side is allowed to ring into the other side.
export const covers = [
  { title:['A passenger','on foot'], voice:'The one who rode', mark:'inland' },
  { title:['A passenger','by ear'], voice:'The one who waited', mark:'seaward' },
]

export const poems = [
  [
    ['No charge for a bicycle.',
     'In the fine rain I wheel',
     'my father aboard.'],
    ['He wrote his name',
     'under the leather seat',
     'in schoolboy capitals.'],
    ['The last two letters',
     'have come off',
     'on the road somewhere.'],
    ['I put my thumb',
     'on the little cold lever.',
     'It will go no further.'],
    ['There is a boy',
     'at the end of the pier',
     'with a gap in his teeth.'],
    ['He takes both hands',
     'out of his pockets',
     'and rings for me.'],
  ],
  [
    ['The trick is to keep',
     'one wet hand cupped',
     'and the other quite flat.'],
    ['An old man taught me.',
     'He could do the sound',
     'of a spoon in a cup.'],
    ['He could do the cup',
     'with the tea still in it',
     'and the cup empty.'],
    ['Here comes his bicycle',
     'on the four o’clock boat,',
     'leading a woman.'],
    ['She has his way',
     'of asking a thing twice',
     'with her thumb.'],
    ['I give her the one',
     'he used to give me',
     'when he came round the bend.'],
  ],
]

// Diatonic positions from middle D. An upper-case letter is a high octave.
// A hyphen holds the same tine. A dot leaves the mechanism empty.
export const strips = [
  ['d--.a. b-.a..','f-e.d. ....a-','b..a.. f-e...','d...d. ......',
   'a--.b. D-.e..','f-..e. d-----'],
  ['A..D-. .b.a..','e..f-. .a....','e..f-. .b....','A--.D. .E.D..',
   '.d..d. .a....','f-.e.. d-----'],
]

// Pitches and natural detuning kept local to the piece. D Dorian.
export const scale={d:0,e:2,f:3,g:5,a:7,b:9,c:10,D:12,E:14,F:15,A:19}
export const ticks=12
export const count=6
export const beat=0.32
export const origin=293.664768

export function leaf(voice,turn) {
  return voice===0?turn+2:7-turn
}
export function turnAt(voice,page) {
  return voice===0?page-2:7-page
}
export function linesFor(page,voice) {
  return poems[voice][turnAt(voice,page)]
}
export function stripAt(page,voice) {
  return strips[voice][turnAt(voice,page)].replaceAll(' ','')
}

// The two entrances must share physical time in the duet. Reflection
// reverses attacks, never the envelope of a note. Held tines carry on.
export function score(voice,paired=false,turns=6) {
  const notes=[]
  for(let turn=0;turn<turns;turn++) {
    const page=leaf(voice,turn)
    for(const side of paired?[voice,1-voice]:[voice]) {
      const strip=stripAt(page,side)
      for(let i=0;i<ticks;i++) {
        if(!(strip[i] in scale)) continue
        let hold=1
        while(strip[i+hold]==='-') hold++
        const tick=turn*ticks+(voice===side?i:ticks-1-i)
        notes.push({tick,pitch:strip[i],side,page,hold})
      }
    }
  }
  return notes.sort((a,b)=>a.tick-b.tick || a.side-b.side)
}
