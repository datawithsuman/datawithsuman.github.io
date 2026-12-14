// A fresh interpreter for each attempt. Public, formative checks only.
onmessage=async ({data})=>{
  const base='https://cdn.jsdelivr.net/pyodide/v0.27.7/full/';
  try {
    importScripts(base+'pyodide.js');
    const py=await loadPyodide({indexURL:base});
    let output='';
    py.setStdout({batched:line=>{if(output.length<1500)output+=line.slice(0,300)+'\n';}});
    py.runPython(data.code);
    const tests=[[6,[2,2,0,5,0,2]],[1,[0]],[4,[1,1,1,1]],[5,[0,1,2,3,4]],[8,[2,0,0,3,7,3,4,6]]];
    const cases=data.full?tests:tests.slice(0,1);
    let n=0;
    const lines=cases.map(([size,draws],i)=>{
      const expected=Array.from({length:size},(_,j)=>j).filter(j=>!draws.includes(j));
      const args=size+', '+JSON.stringify(draws);
      py.runPython('_answer = out_of_bag('+args+')');
      const correct=py.runPython('type(_answer) is list and all(type(x) is int for x in _answer) and _answer == '+JSON.stringify(expected));
      if(correct)n++;
      return (correct?'✓':'✕')+' Test '+(i+1)+'   '+(correct?'Passed':'Expected '+JSON.stringify(expected)+' for '+args+'\nGot '+py.runPython('repr(_answer)[:200]'));
    });
    postMessage({text:n+'/'+cases.length+' passed\n'+lines.join('\n')+'\n'+output,passed:n===cases.length});
  }catch(e){postMessage({text:String(e).slice(-900)});}
};
