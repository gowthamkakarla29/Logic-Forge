function LogicDiagram({ type }: { type: 'halfAdder' | 'halfSub' | 'fullAdder' | 'fullSub' | 'mux2' | 'mux4' }) {
  const wire = (d: string) => <path d={d} />
  if (type === 'halfAdder') return <svg className="reference-svg" viewBox="0 0 700 300" role="img" aria-label="Half adder gate diagram">
    <g className="ref-wire">{wire('M55 80H210')}{wire('M55 220H155V120H210')}{wire('M55 80H145V205H210')}{wire('M55 220H210')}{wire('M350 120H610')}{wire('M350 205H610')}</g>
    <g className="ref-gate"><path d="M210 65 Q280 65 330 120 Q280 175 210 175 Q238 120 210 65Z"/><text x="270" y="126">XOR</text><path d="M210 170H275Q350 170 350 205Q350 240 275 240H210Z"/><text x="280" y="211">AND</text></g>
    <g className="ref-label"><text x="28" y="86">A</text><text x="28" y="226">B</text><text x="620" y="126">SUM</text><text x="620" y="211">CARRY</text></g>
  </svg>
  if (type === 'halfSub') return <svg className="reference-svg" viewBox="0 0 700 320" role="img" aria-label="Half subtractor gate diagram">
    <g className="ref-wire">{wire('M55 75H210')}{wire('M55 235H155V115H210')}{wire('M55 75H135V230H170')}{wire('M55 235H285')}{wire('M350 115H610')}{wire('M230 230H285')}{wire('M425 225H610')}</g>
    <g className="ref-gate"><path d="M210 60 Q280 60 330 115 Q280 170 210 170 Q238 115 210 60Z"/><text x="270" y="121">XOR</text><path d="M170 205L220 230L170 255Z"/><circle cx="228" cy="230" r="8"/><text x="193" y="235" className="tiny">NOT</text><path d="M285 185H350Q425 185 425 225Q425 265 350 265H285Z"/><text x="355" y="231">AND</text></g>
    <g className="ref-label"><text x="28" y="81">A</text><text x="28" y="241">B</text><text x="620" y="121">DIFF</text><text x="620" y="231">BORROW</text></g>
  </svg>
  if (type === 'fullAdder') return <svg className="reference-svg" viewBox="0 0 820 380" role="img" aria-label="Full adder gate diagram">
    <g className="ref-wire">{wire('M45 70H170')}{wire('M45 150H170')}{wire('M45 300H390V135H440')}{wire('M310 110H440')}{wire('M310 110H345V235H390')}{wire('M45 70H120V250H180')}{wire('M45 150H135V270H180')}{wire('M565 135H750')}{wire('M320 255H390')}{wire('M530 235H750')}</g>
    <g className="ref-gate"><path d="M170 55 Q245 55 295 110 Q245 165 170 165 Q198 110 170 55Z"/><text x="235" y="116">XOR</text><path d="M440 80 Q515 80 565 135 Q515 190 440 190 Q468 135 440 80Z"/><text x="505" y="141">XOR</text><path d="M180 215H245Q320 215 320 255Q320 295 245 295H180Z"/><text x="250" y="261">AND</text><path d="M390 195H455Q530 195 530 235Q530 275 455 275H390Z"/><text x="460" y="241">AND</text><path d="M560 220 Q625 220 675 270 Q625 320 560 320 Q585 270 560 220Z"/><text x="615" y="276">OR</text></g>
    <g className="ref-wire">{wire('M320 255H575V255')}{wire('M530 235H575V285')}{wire('M675 270H750')}</g>
    <g className="ref-label"><text x="18" y="76">A</text><text x="18" y="156">B</text><text x="10" y="306">Cin</text><text x="760" y="141">SUM</text><text x="760" y="276">Cout</text></g>
  </svg>
  if (type === 'fullSub') return <svg className="reference-svg" viewBox="0 0 840 410" role="img" aria-label="Full subtractor gate diagram">
    <g className="ref-wire">{wire('M45 70H170')}{wire('M45 150H170')}{wire('M310 110H440')}{wire('M45 320H390V135H440')}{wire('M565 135H760')}{wire('M45 70H115V255H155')}{wire('M45 150H235')}{wire('M310 110H345V290H380')}{wire('M45 320H380')}</g>
    <g className="ref-gate"><path d="M170 55 Q245 55 295 110 Q245 165 170 165 Q198 110 170 55Z"/><text x="235" y="116">XOR</text><path d="M440 80 Q515 80 565 135 Q515 190 440 190 Q468 135 440 80Z"/><text x="505" y="141">XOR</text><path d="M155 230L205 255L155 280Z"/><circle cx="213" cy="255" r="8"/><text x="180" y="260" className="tiny">NOT</text><path d="M235 220H300Q370 220 370 260Q370 300 300 300H235Z"/><text x="305" y="266">AND</text><path d="M380 260H445Q515 260 515 300Q515 340 445 340H380Z"/><text x="450" y="306">AND</text><path d="M550 255 Q620 255 670 305 Q620 355 550 355 Q578 305 550 255Z"/><text x="610" y="311">OR</text></g>
    <g className="ref-wire">{wire('M221 255H235')}{wire('M370 260H565V288')}{wire('M515 300H565V322')}{wire('M670 305H760')}</g>
    <g className="ref-label"><text x="18" y="76">A</text><text x="18" y="156">B</text><text x="5" y="326">Bin</text><text x="770" y="141">DIFF</text><text x="770" y="311">Bout</text></g>
  </svg>
  if (type === 'mux2') return <svg className="reference-svg" viewBox="0 0 700 320" role="img" aria-label="2 to 1 multiplexer gate diagram">
    <g className="ref-wire">{wire('M45 70H200')}{wire('M45 180H200')}{wire('M45 275H120V120H160')}{wire('M120 275H320V205')}{wire('M340 105H400')}{wire('M340 205H400')}{wire('M520 155H625')}</g>
    <g className="ref-gate"><path d="M160 95L205 120L160 145Z"/><circle cx="213" cy="120" r="8"/><text x="180" y="125" className="tiny">NOT</text><path d="M200 55H275Q340 55 340 105Q340 155 275 155H200Z"/><text x="270" y="111">AND</text><path d="M200 155H275Q340 155 340 205Q340 255 275 255H200Z"/><text x="270" y="211">AND</text><path d="M400 95 Q470 95 520 155 Q470 215 400 215 Q428 155 400 95Z"/><text x="460" y="161">OR</text></g>
    <g className="ref-wire">{wire('M221 120H235V110')}</g><g className="ref-label"><text x="20" y="76">I0</text><text x="20" y="186">I1</text><text x="20" y="281">S</text><text x="635" y="161">Y</text></g>
  </svg>
  return <svg className="reference-svg" viewBox="0 0 720 330" role="img" aria-label="4 to 1 multiplexer block diagram"><g className="ref-wire">{wire('M55 55H240')}{wire('M55 110H240')}{wire('M55 165H240')}{wire('M55 220H240')}{wire('M145 285V250H300')}{wire('M205 305V250H360')}{wire('M480 140H620')}</g><g className="mux-block"><path d="M240 35L480 90L480 220L240 275Z"/><text x="360" y="145">4 : 1</text><text x="360" y="178">MUX</text></g><g className="ref-label"><text x="25" y="61">I0</text><text x="25" y="116">I1</text><text x="25" y="171">I2</text><text x="25" y="226">I3</text><text x="128" y="312">S1</text><text x="190" y="327">S0</text><text x="630" y="146">Y</text></g></svg>
}

const HA=[['0','0','0','0'],['0','1','1','0'],['1','0','1','0'],['1','1','0','1']]
const HS=[['0','0','0','0'],['0','1','1','1'],['1','0','1','0'],['1','1','0','0']]
const FA=[['0','0','0','0','0'],['0','0','1','1','0'],['0','1','0','1','0'],['0','1','1','0','1'],['1','0','0','1','0'],['1','0','1','0','1'],['1','1','0','0','1'],['1','1','1','1','1']]
const FS=[['0','0','0','0','0'],['0','0','1','1','1'],['0','1','0','1','1'],['0','1','1','0','1'],['1','0','0','1','0'],['1','0','1','0','0'],['1','1','0','0','0'],['1','1','1','1','1']]

function Table({headers,rows}:{headers:string[];rows:string[][]}){return <div className="reference-table-wrap"><table className="reference-table"><thead><tr>{headers.map(h=><th key={h}>{h}</th>)}</tr></thead><tbody>{rows.map((r,i)=><tr key={i}>{r.map((v,j)=><td key={j}>{v}</td>)}</tr>)}</tbody></table></div>}
function Card({n,title,desc,headers,rows,eq,type}:{n:string;title:string;desc:string;headers:string[];rows:string[][];eq:string;type:Parameters<typeof LogicDiagram>[0]['type']}){return <article className="reference-card"><div className="reference-card-head"><span>{n}</span><div><h3>{title}</h3><p>{desc}</p></div></div><Table headers={headers} rows={rows}/><div className="reference-equation">{eq}</div><LogicDiagram type={type}/></article>}

export function ReferenceCircuits(){return <section className="reference-section" id="building-blocks"><div className="reference-heading"><span className="hero-kicker">Digital logic building blocks</span><h2>Adders, subtractors & multiplexers</h2><p>Reference circuits with truth/selection tables, equations, and clearer gate-level signal paths. No input is required.</p></div><div className="reference-grid">
<Card n="01" title="Half Adder" desc="Adds A and B." headers={['A','B','SUM','CARRY']} rows={HA} eq="SUM = A ⊕ B   ·   CARRY = AB" type="halfAdder"/>
<Card n="02" title="Full Adder" desc="Adds A, B and carry-in Cin." headers={['A','B','Cin','SUM','Cout']} rows={FA} eq="SUM = A ⊕ B ⊕ Cin   ·   Cout = AB + Cin(A ⊕ B)" type="fullAdder"/>
<Card n="03" title="Half Subtractor" desc="Subtracts B from A." headers={['A','B','DIFF','BORROW']} rows={HS} eq="DIFF = A ⊕ B   ·   BORROW = A'B" type="halfSub"/>
<Card n="04" title="Full Subtractor" desc="Subtracts B and borrow-in Bin from A." headers={['A','B','Bin','DIFF','Bout']} rows={FS} eq="DIFF = A ⊕ B ⊕ Bin   ·   Bout = A'B + Bin(A ⊕ B)'" type="fullSub"/>
<Card n="05" title="2:1 Multiplexer" desc="S=0 selects I0; S=1 selects I1." headers={['S','Selected input','Output']} rows={[["0","I0","Y = I0"],["1","I1","Y = I1"]]} eq="Y = S'I0 + SI1" type="mux2"/>
<Card n="06" title="4:1 Multiplexer" desc="S1,S0 select one of four inputs." headers={['S1','S0','Selected','Output']} rows={[["0","0","I0","Y = I0"],["0","1","I1","Y = I1"],["1","0","I2","Y = I2"],["1","1","I3","Y = I3"]]} eq="Y = S1'S0'I0 + S1'S0I1 + S1S0'I2 + S1S0I3" type="mux4"/>
</div></section>}
