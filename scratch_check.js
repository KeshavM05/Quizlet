const fs = require('fs');
const content = fs.readFileSync('index.html', 'utf8');
const match = content.match(/const apsc221Data\s*=\s*(\/\/[\s\S]*?)?(\[[\s\S]*?\]);/);
if (match) {
    let raw = match[2];
    let d;
    try {
        eval('d = ' + raw);
    } catch(e) {
        console.error("Eval failed");
        process.exit();
    }
    
    let errs = 0;
    d.forEach((item, i) => {
        if(item.options && !item.options.includes(item.a)) {
            console.log("Mismatch on Q" + (i+1));
            console.log(" a: " + item.a);
            console.log(" options:", item.options);
            errs++;
        }
    });
    console.log(errs + " errors found.");
} else {
    console.log("No match found.");
}
