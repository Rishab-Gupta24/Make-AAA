// node names.js [part] : names of the shape sliders
const S = __dirname + '/../studio/'; require(S + 'data.js'); require(S + 'core.js'); require(S + 'anatomy.js'); Core.load(PACK).then(() => { console.log(Object.keys(Core.control).filter(k => !process.argv[2] || k.includes(process.argv[2])).join('\n')); process.exit(0); });
