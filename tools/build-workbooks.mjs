import fs from 'node:fs/promises';
import path from 'node:path';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

const [root, output] = process.argv.slice(2);
const spec = JSON.parse(await fs.readFile(path.join(root, 'core/workbook-v030.json'), 'utf8'));
const layout = JSON.parse(await fs.readFile(path.join(root, 'core/layout-v031.json'), 'utf8'));
const { first_data_row: first } = spec;
const sectionOffset = i => layout.sections[i].row + 2 - first;
const physicalRow = (i, r) => r + sectionOffset(i);
const sectionEnd = i => layout.sections[i].capacity + first - 1;
const assignmentFields = a => a[3].split(' ');
const yesNo = ['YES', 'NO'];
const mandatory = [...yesNo, 'CONDITIONAL'];
const modes = ['TEMPLATE', 'VIEW_SELECTION', 'CROSS_MODULE_VALIDATION', 'GENERATE', 'VALIDATE', 'COMPLETE', 'CORRECT', 'EXTEND', 'COMPARE', 'PROFILE'];
const objects = ['CUSTOMER', 'MATERIAL'];
const status = ['Zorunlu giriş [REQUIRED]', 'İsteğe bağlı giriş [OPTIONAL]', 'Görüntüle [DISPLAY]', 'Gizle [HIDDEN]'];
const orgLabel = code => spec.org_labels[code];
const fieldLabel = code => `${spec.field_labels[code] || code} [${code}]`;
const viewLabel = (obj, name) => spec.view_labels.find(r => r[0] === obj && r[1] === name)?.[2] ?? name;
const assignmentLabel = a => `${a[1]} [${a[0]}]`;
const unique = values => [...new Set(values)].sort((a, b) => a.localeCompare(b, 'tr'));
const code = cell => `IFERROR(MID(${cell},FIND("[",${cell})+1,FIND("]",${cell})-FIND("[",${cell})-1),${cell})`;
const tableKey = cell => `SUBSTITUTE(SUBSTITUTE(${cell},"/","_"),"-","_")`;
const column = number => number < 26 ? String.fromCharCode(65 + number) : column(Math.floor(number / 26) - 1) + column(number % 26);

function setup() {
  const book = Workbook.create();
  const tabs = layout.tabs.map(([name]) => book.worksheets.add(name));
  const sheets = [];
  const navigate = [];
  const groups = [];
  layout.tabs.forEach(([name, guide, sections], tabIndex) => {
    const tab = tabs[tabIndex];
    const lastCol = column(Math.max(...sections.map(i => (layout.sections[i].labels || spec.sheets[i - 1].labels).length)) - 1);
    tab.showGridLines = false;
    tab.freezePanes.freezeRows(4);
    const title = tab.getRange(`A1:${lastCol}1`);
    title.merge();
    title.format = {fill:'#143851', font:{name:'Helvetica Neue', color:'#FFFFFF', size:16, bold:true}};
    title.format.rowHeight = 30;
    tab.getRange('A1').values = [[name]];
    const description = tab.getRange(`A2:${lastCol}2`);
    description.merge();
    description.format = {fill:'#E4F2F5', font:{name:'Helvetica Neue', color:'#17324B', size:11}, wrapText:true, rowHeight:26};
    tab.getRange('A2').values = [[guide]];
    tab.getRange('A3').values = [[`v${layout.version} · Açık mavi giriş · Gri otomatik · Ek satırlar için soldaki + işaretini açın`]];
    tab.getRange(`A3:${lastCol}3`).merge();
    tab.getRange(`A3:${lastCol}3`).format.font = {name:'Helvetica Neue',color:'#385D70',size:10};
    sections.forEach((i, position) => {
      const navColumn = column(position);
      tab.getRange(`${navColumn}4`).values = [[layout.sections[i].title]];
      tab.getRange(`${navColumn}4`).format = {fill:'#DDEDF3', font:{name:'Helvetica Neue',color:'#005B67',bold:true,size:10},wrapText:true,rowHeight:30};
      navigate.push([tabIndex + 1, `${navColumn}4`, `A${layout.sections[i].row}`]);
      sheets[i - 1] = tab;
    });
  });
  let lookupCol = 26;
  const names = new Set();
  function list(name, values) {
    if (names.has(name) || !values.length) throw new Error(`Invalid lookup ${name}`);
    names.add(name);
    const c = column(lookupCol++);
    tabs[0].getRange(`${c}1`).values = [[name]];
    const range = tabs[0].getRange(`${c}2:${c}${values.length + 1}`);
    range.values = values.map(v => [v]);
    book.names.add(name, range);
    return name;
  }
  const address = (i, range) => range.replace(/([A-Z]+)([0-9]+)/g, (_, c, r) => c + physicalRow(i, Number(r)));
  const get = (i, range) => sheets[i - 1].getRange(address(i, range));
  function validation(i, target, formula, custom = false) {
    formula = formula.replace(/(\$[A-Z]+)5\b/g, (_, c) => c + physicalRow(i, first));
    get(i, target).dataValidation = {
      rule: {type: 'list', formula1: formula},
      ignoreBlanks: true,
      inCellDropDown: true,
      errorAlert: {show: true, style: custom ? 'warning' : 'stop', title: 'SAP alan seçimi',
        message: custom ? 'Aday katalog dışında. SAP alanını teyit edin.' : 'Önce ilgili üst alanı seçip listeden bir değer girin.'},
    };
  }
  const bind = (i, c, f, custom) => validation(i, `${c}${first}:${c}${sectionEnd(i)}`, f, custom);
  const formulas = (i, c, fn) => {
    get(i, `${c}${first}:${c}${sectionEnd(i)}`).formulas =
      Array.from({length: layout.sections[i].capacity}, (_, n) => [fn(physicalRow(i, n + first))]);
  };
  const lookup = (cell, key, value) => `IF(${cell}="","",IFERROR(INDEX(${value},MATCH(${cell},${key},0)),""))`;
  const indirect = expression => `INDIRECT(${expression})`;
  const depend = expression => indirect(`IFERROR(IF(ISREF(INDIRECT(${expression})),${expression},"dv_empty"),"dv_empty")`);
  const technical = c => r => `=IF(${c}${r}="","",${code(c+r)})`;
  const readonly = {1:'AC', 3:'DE', 4:'E', 5:'EF', 6:'EM', 7:'G', 9:'MN', 12:'I'};

  spec.sheets.forEach((meta, ix) => {
    const i = ix + 1;
    const sheet = sheets[ix];
    const section = layout.sections[i];
    const labels = section.labels || meta.labels;
    const end = column(labels.length - 1);
    const heading = sheet.getRange(`A${section.row}:${end}${section.row}`);
    heading.merge();
    sheet.getRange(`A${section.row}`).values = [[section.title]];
    heading.format = {fill:'#143851', font:{name:'Helvetica Neue',size:11,bold:true,color:'#FFFFFF'},rowHeight:22};
    const header = get(i,`A4:${end}4`);
    header.values = [labels];
    header.format = {fill:'#00777E',font:{name:'Helvetica Neue',size:10,bold:true,color:'#FFFFFF'},wrapText:true,rowHeight:30};
    const body = get(i,`A${first}:${end}${sectionEnd(i)}`);
    body.format = {fill:'#F4FAFF',font:{name:'Helvetica Neue',size:10,color:'#17324B'},rowHeight:17};
    for (const [n] of labels.entries()) {
      const c = column(n);
      const range = get(i,`${c}${first}:${c}${sectionEnd(i)}`);
      if ((i === 5 ? 'CJ' : readonly[i] || '').includes(c)) range.format.fill = '#E9EEF2';
      else range.setNumberFormat('@');
    }
    for (const c of ({2:'D',6:'H',8:'DEJKL',10:'F',12:'FG'}[i] || '')) {
      get(i,`${c}${first}:${c}${sectionEnd(i)}`).setNumberFormat('0');
    }
    if (i === 5) {
      get(i,`A5:J${sectionEnd(i)}`).format.rowHeight = 31;
      for (const c of ['A','C','J']) get(i,`${c}5:${c}${sectionEnd(i)}`).format.wrapText = true;
    }
  });
  const widths = [
    [29,28,59,25,28,20,21,28],
    [44,27,51,16,16,16,16,15,28,44],
    [18,27,22,36,31,19,16,16,16,28,18,18,20,28,33],
    [23,20,24,30,18,22,25,27,20,16,16,21,18,26,24,22,23],
    [20,22,34,24,29,17,17,25,23],
  ];
  for (const [i, tab] of tabs.entries()) {
    widths[i].forEach((width,c) => {tab.getRange(`${column(c)}1`).format.columnWidth=width;});
  }
  list('dv_empty', [null]);
  list('dv_objects', objects);
  list('dv_yes_no', yesNo);
  list('dv_mandatory', mandatory);
  list('dv_modes', modes);
  list('dv_numbering', ['INTERNAL','EXTERNAL']);
  list('dv_status', status);
  list('dv_org', Object.values(spec.org_labels));
  list('dv_org_code', Object.keys(spec.org_labels));
  list('dv_assignment', spec.assignments.map(assignmentLabel));
  list('dv_img', spec.assignments.map(a => `SPRO / Enterprise Structure / ${/Definition|derived/.test(a[2]) ? '' : 'Assignment / '}${a[2]}`));
  list('dv_sources', ['FIXED', 'ALLOWED', 'DERIVED', 'SEQUENTIAL', 'MANUAL']);
  list('dv_operators', ['EQ', 'NE', 'IN', 'IS_BLANK']);
  list('dv_actions', ['ALLOW', 'REQUIRE', 'FORBID']);
  list('dv_types', ['CHAR', 'NUMC', 'CUKY', 'UNIT', 'DATS', 'TIMS', 'DEC', 'CURR', 'QUAN', 'INT', 'DATE', 'DECIMAL', 'INTEGER', 'TEXT']);
  list('dv_strategy', ['BALANCED', 'FIXED', 'ALLOWED', 'DERIVED', 'REFERENCE', 'SEQUENTIAL', 'SYNTHETIC', 'MANUAL']);
  list('dv_operation', ['GENERATE','VALIDATE','COMPLETE','CORRECT','EXTEND','COMPARE','PROFILE']);
  list('dv_id_CUSTOMER', ['KUNNR', 'PARTNER']);
  list('dv_id_MATERIAL', ['MATNR']);
  spec.assignments.forEach(a => list(`dva_${a[0]}`, a[3].split(' ').map(orgLabel)));
  for (const object of objects) {
    const views = spec.views.filter(r => r[0] === object);
    const fields = spec.fields.filter(r => r[0] === object);
    const modules = unique(views.map(r => r[1]));
    list(`dvm_${object}`, modules);
    list(`dvv_${object}`, unique(views.map(r => viewLabel(object, r[2]))));
    for (const module of modules) {
      list(`dvv_${object}_${module}`, unique(views.filter(r => r[1] === module).map(r => viewLabel(object, r[2]))));
    }
    const tables = unique(fields.map(r => r[2]));
    list(`dvt_${object}`, tables);
    for (const table of tables) {
      list(`dvf_${object}_${table}`, unique(fields.filter(r => r[2] === table).map(r => fieldLabel(r[3]))));
    }
    list(`dvq_${object}`, unique(fields.map(r => `${r[2]}.${r[3]}`)));
  }
  const keys = spec.views.map(r => [r[0] + '|' + r[1] + '|' + viewLabel(r[0], r[2]), r[3], r[4]]);
  list('dv_view_key', keys.map(r => r[0]));
  list('dv_view_table', keys.map(r => r[1]));
  list('dv_view_grain', keys.map(r => r[2]));
  list('dv_field_code', Object.keys(spec.field_labels));
  list('dv_field_label', Object.values(spec.field_labels));

  validation(1, 'B8', 'dv_modes');
  bind(2,'A','dv_objects'); bind(2,'B','dv_yes_no'); bind(2,'C','dv_operation'); bind(2,'E','dv_numbering');
  bind(3,'A','dv_objects'); bind(3,'B',depend('"dvm_"&$A5')); bind(3,'C',depend('"dvv_"&$A5&"_"&$B5'));
  bind(3,'F','dv_yes_no'); bind(3,'G','dv_mandatory');
  for (const [c, n] of [['D','dv_view_table'], ['E','dv_view_grain']]) {
    formulas(3,c,r => '=' + lookup(`$A${r}&"|"&$B${r}&"|"&$C${r}`, 'dv_view_key', n));
  }
  bind(4,'A','dv_objects'); bind(4,'B','dv_org');
  formulas(4,'E',r => '=' + lookup(`B${r}`,'dv_org','dv_org_code'));
  list('dv_assignment_components', spec.assignments.map(a => assignmentFields(a).map(orgLabel).join(' → ')));
  bind(5,'A','dv_assignment');
  bind(5,'H','dv_yes_no');
  formulas(5,'C',r => '=' + lookup(`A${r}`,'dv_assignment','dv_assignment_components'));
  formulas(5,'J',r => '=' + lookup(`A${r}`,'dv_assignment','dv_img'));
  bind(6,'B',depend('"dvv_"&$A5'),true);
  bind(6,'F','dv_mandatory'); bind(6,'G','dv_types',true); bind(6,'I','dv_yes_no'); bind(6,'L','dv_yes_no');
  bind(6,'N','dv_status');
  formulas(6,'M',technical('D'));
  formulas(6,'E',r => '=' + lookup(`M${r}`, 'dv_field_code','dv_field_label'));
  for (const [i, obj, table, field, result] of [[6,'A','C','D','M'],[7,'A','B','C','G'],[9,'B','C','D','M'],[9,'B','G','H','N'],[12,'A','B','C','I']]) {
    if (!(i === 9 && table === 'G')) bind(i,obj,'dv_objects');
    bind(i,table,depend(`"dvt_"&$${obj}5`),true);
    bind(i,field,depend(`"dvf_"&$${obj}5&"_"&${tableKey('$'+table+'5')}`),true);
    if (i !== 6) formulas(i,result,technical(field));
  }
  bind(8,'A','dv_objects'); bind(8,'B',depend('"dv_id_"&$A5'),true); bind(8,'G','dv_sources');
  bind(9,'I','dv_operators'); bind(9,'K','dv_actions');
  bind(10,'A','dv_objects'); bind(10,'B',depend('"dvq_"&$A5'),true); bind(10,'C','dv_strategy',true);
  bind(11,'A','dv_objects'); bind(11,'D',depend('"dvq_"&$A5'),true);
  for (const [value, fill] of [['REQUIRED','#FFF1D2'],['OPTIONAL','#E3F3DF'],['DISPLAY','#E3EEFB'],['HIDDEN','#F0E7F1']]) {
    get(6,'N5:N1000').conditionalFormats.addCustom(`ISNUMBER(SEARCH("[${value}]",N${physicalRow(6,5)}))`, {fill});
  }
  return { book, sheets, lookupCol, get, navigate, groups };
}

const metadata = [
  ['Project', 'Proje / test çevrimi'], ['SAP Release', 'SAP ürünü ve sürümü'],
  ['Purpose', 'Veri kullanım amacı'], ['Mode', 'Çalışma modu'],
  ['Output Language', 'Rapor dili'], ['Target Template', 'Hedef yükleme dosyası'],
  ['Workbook Version', 'Şablon sürümü'],
];
const guides = ['Proje adı veya test çevrimi kimliği', 'Örn. ECC 6.0 EHP8 veya S/4HANA 2023 FPS02',
  'Örn. SD entegrasyon testi', 'Listeden çalışma modunu seçin', 'Örn. TR, EN',
  'Ayrı hedef Excel dosyasının adı', 'Bu sürümün sözleşme işareti'];

function shape(index, row) {
  const w = [...row];
  if ([3,6].includes(index)) w[index === 3 ? 2 : 1] = viewLabel(w[0], w[index === 3 ? 2 : 1]);
  if (index === 5) {
    w[0] = assignmentLabel(spec.assignments.find(a => a[0] === w[0]));
    w[2] = orgLabel(w[2]);
  }
  for (const c of ({4:[1],6:[3],7:[2],9:[3,7],12:[2]}[index] || [])) {
    if (w[c]) w[c] = index === 4 ? orgLabel(w[c]) : (spec.field_labels[w[c]] ? fieldLabel(w[c]) : w[c]);
  }
  if (index === 6 && w[13]) w[13] = status.find(s => s.endsWith(`[${w[13]}]`));
  return w;
}

async function make(file, data = {}) {
  const {book,lookupCol,get,navigate,groups} = setup();
  function writeRow(i,r,values) {
    values.forEach((value,c) => {
      if (value !== null && value !== undefined) get(i,`${column(c)}${r}`).values = [[value]];
    });
  }
  metadata.forEach(([key, label],i) => writeRow(1,first+i,[label, key === 'Workbook Version' ? layout.version : data.project?.[key],guides[i]]));
  const all = {
    2: objects.map(o => data[2]?.find(row => row[0] === o) || [o]),
    3: spec.views.map(r => [r[0],r[1],r[2],null,null,...(data[3]?.find(v => v.slice(0,3).every((v,j)=>v===r[j]))?.slice(5) || [])]),
    6: spec.fields.map(r => {
      const selected = data[6]?.find(v => v.slice(0,4).every((v,j)=>v===r[j]));
      return selected || r;
    }),
  };
  for (const i of [4,7,8,9,10,11,12]) all[i] = data[i] || [];
  if (data[6]) all[6].push(...data[6].filter(r => !spec.fields.some(v => r.slice(0,4).every((value,j)=>value===v[j]))));
  const tuples = new Map();
  for (const row of data[5] || []) {
    const key = JSON.stringify(row.slice(0,2));
    if (!tuples.has(key)) tuples.set(key, []);
    tuples.get(key).push(row);
  }
  all[5] = [...tuples.values()].map(rows => {
    const [id, tuple] = rows[0];
    const assignment = spec.assignments.find(a => a[0] === id);
    const values = assignmentFields(assignment).map(field => rows.find(r => r[2] === field)?.[3]);
    while (values.length < 4) values.push(null);
    return [assignmentLabel(assignment), tuple, null, ...values, rows.every(r => r[6] === 'YES') ? 'YES' : null,
      unique(rows.map(r => r[7]).filter(Boolean)).join(' / ')];
  });
  for (const [key, rows] of Object.entries(all)) {
    const i = Number(key);
    rows.forEach((row,n) => writeRow(i,first+n,i === 5 ? row : shape(i,row)));
  }
  const peek = {3:10,4:8,5:8,6:12,7:8,8:8,9:8,10:8,11:8,12:16};
  for (const [t, [, , sections]] of layout.tabs.entries()) {
    for (const i of sections) {
      if (!peek[i]) continue;
      const section = layout.sections[i];
      const entered = (all[i] || []).findLastIndex(row =>
        i === 3 ? row[5] === 'YES' : i === 6 ? row[11] === 'YES' : true) + 1;
      const start = section.row + 2 + Math.max(peek[i], entered);
      const end = section.row + 1 + section.capacity;
      if (start <= end) groups.push([t+1,start,end]);
    }
  }
  const xlsx = await SpreadsheetFile.exportXlsx(book);
  await xlsx.save(file);
  await fs.writeFile(file+'.layout.json', JSON.stringify({lookupCol,navigate,groups}));
}
await fs.mkdir(output, {recursive:true});
await make(path.join(output, 'SAP_Master_Data_Requirements_v0.3.1.xlsx'));
for (const scenario of ['customer-sales-area','material-numbering']) {
  const directory = path.join(root,'examples',scenario);
  const data = JSON.parse(await fs.readFile(path.join(directory, 'requirements-v030.json'), 'utf8'));
  await make(path.join(directory,'requirements-v031.xlsx'), data);
}
