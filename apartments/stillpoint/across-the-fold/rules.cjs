// Load the exact logic of the standalone reading edition for Node tests.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm')
const page=fs.readFileSync(path.join(__dirname,'index.html'),'utf8')
const source=page.split('<script id="fold-engine">')[1].split('</script>')[0]
module.exports={Fold:vm.runInNewContext(source+'\nFold')}
