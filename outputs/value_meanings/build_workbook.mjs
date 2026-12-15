import fs from 'node:fs/promises';
import path from 'node:path';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

const root = path.resolve('C:/Users/swind/Documents/ChatGPT/464proj');
const outputDir = path.join(root, 'outputs', 'value_meanings');
const inputDir = path.join(root, 'data', 'interim');

async function readCsv(name) {
  const csv = await fs.readFile(path.join(inputDir, name), 'utf8');
  const temp = await Workbook.fromCSV(csv, { sheetName: 'Imported' });
  return temp.worksheets.getItemAt(0).getUsedRange().values;
}

const [codeRows, numericRows, summary] = await Promise.all([
  readCsv('observed_value_meanings.csv'),
  readCsv('numeric_field_meanings.csv'),
  fs.readFile(path.join(inputDir, 'value_meanings_summary.json'), 'utf8').then(JSON.parse),
]);
const book = Workbook.create({ defaultFont: 'Helvetica Neue' });
const overview = book.worksheets.add('Özet');
const codes = book.worksheets.add('Kod anlamları');
const numeric = book.worksheets.add('Sayısal alanlar');
const blue = '#17324D';
const light = '#DCE8F3';

function title(sheet, label, lastColumn) {
  sheet.showGridLines = false;
  sheet.getRange('A:A').format.columnWidth = 2.83203125;
  sheet.getRange('B2').values = [[label]];
  sheet.getRange('B2').format.font = { name: 'Helvetica Neue', size: 14, bold: true, color: blue };
  sheet.getRange(`B2:${lastColumn}2`).format.borders = { bottom: { style: 'thin', color: '#9CB6CC' } };
  sheet.getRange('B3').values = [[sheet.name]];
  sheet.getRange('B3').format.font = { name: 'Helvetica Neue', size: 10, color: '#64748B' };
}

function writeTable(sheet, matrix, labels, widths, tableName) {
  const data = [labels, ...matrix.slice(1)];
  for (let offset = 0; offset < data.length; offset += 700) {
    const chunk = data.slice(offset, offset + 700);
    sheet.getRangeByIndexes(4 + offset, 1, chunk.length, labels.length).values = chunk;
  }
  const used = sheet.getRangeByIndexes(4, 1, data.length, labels.length);
  used.format.font = { name: 'Helvetica Neue', size: 10, color: '#263747' };
  used.format.rowHeight = 14;
  const header = sheet.getRangeByIndexes(4, 1, 1, labels.length);
  header.format.fill = light;
  header.format.font = { name: 'Helvetica Neue', size: 10, bold: true, color: blue };
  header.format.horizontalAlignment = 'center';
  header.format.rowHeight = 25;
  for (let col = 0; col < widths.length; col++) {
    sheet.getRangeByIndexes(0, col + 1, 1, 1).format.columnWidth = widths[col];
  }
  const table = sheet.tables.add(used.address, true, tableName);
  table.showFilterButton = true;
  sheet.freezePanes.freezeRows(5);
}

title(overview, 'NSCH 2023 gözlenen kod anlamları', 'G');
overview.getRange('B5:C13').values = [
  ['Veri kaydı', summary.dataset_rows],
  ['İncelenen sütun', summary.dataset_columns],
  ['Gözlenen sütun-değer çifti', summary.observed_column_value_pairs],
  ['Resmî yanıt seçenekleriyle eşleşen', summary.evidence_counts.official_answer_option],
  ['Resmî sayısal aralıkta olan', summary.evidence_counts.official_numeric_range],
  ['Yaş veya atlama denetimiyle açıklanan', summary.evidence_counts.form_audit + summary.evidence_counts.skip_audit],
  ['Kullanıcı kuralıyla NA yapılan', summary.evidence_counts.user_policy],
  ['Kod anlamı doğrulanmayan sütun', summary.unverified_columns],
  ['Resmî sayısal aralık dışında gözlem', summary.evidence_counts.numeric_range_exception],
];
overview.getRange('B5:C13').format.font = { name: 'Helvetica Neue', size: 10, color: '#263747' };
overview.getRange('B5:C13').format.rowHeight = 14;
overview.getRange('B5:B13').format.columnWidth = 43;
overview.getRange('C5:C13').format.columnWidth = 22;
overview.getRange('C5:C13').format.numberFormat = '#,##0';
overview.getRange('B16').values = [['Kullanım notları']];
overview.getRange('B16:G16').format.fill = light;
overview.getRange('B16').format.font = { name: 'Helvetica Neue', size: 10, bold: true, color: blue };
overview.getRange('B18:C21').values = [
  ['Kod anlamları', 'Her gözlenen kategori/kod için sayı, anlam, kanıt ve kaynak. Filtreleri kullanın.'],
  ['Sayısal alanlar', 'Gerçek ölçümler ve kimlik/ağırlık alanlarının aralık özeti.'],
  ['NA kodları', 'Temizleme kararıdır; bir anket yanıtı veya tüm sütunlarda aynı kategori değildir.'],
  ['Özellik seçimi', 'Bu dosya kodları açıklar. Hangi sütunun modele gireceği ayrıca kararlaştırılır.'],
];
overview.getRange('B18:B21').format.font = { name: 'Helvetica Neue', size: 10, bold: true, color: blue };
overview.getRange('C18:C21').format.columnWidth = 95;
overview.getRange('B18:C21').format.rowHeight = 20;
overview.getRange('B24').values = [['Örnek eşleşmeler']];
overview.getRange('B24:G24').format.fill = light;
overview.getRange('B24').format.font = { name: 'Helvetica Neue', size: 10, bold: true, color: blue };
overview.getRange('B26:D30').values = [
  ['SC_SEX', '1', 'Male (resmî yanıt seçeneği)'],
  ['K7Q84_R', '1', 'Always (resmî yanıt seçeneği)'],
  ['K7Q84_R', '90', '0–5 yaş formunun dışında'],
  ['BIRTHWT_OZ_S', '99', 'Geçerli doğum ağırlığı, ons'],
  ['flrish6to17_23', '1', 'Türetilmiş göstergenin bu kodu henüz doğrulanmadı'],
];
overview.getRange('D26:D30').format.columnWidth = 61;
overview.getRange('B26:D30').format.rowHeight = 20;

title(codes, 'Sütun bazında kod anlamları', 'J');
codeRows.forEach((row, index) => {
  if (index === 0) return;
  row[4] = Number(row[4]);
});
writeTable(codes, codeRows,
  ['Sütun', 'Açıklama', 'Form', 'Gözlenen değer', 'Çocuk sayısı', 'Kod anlamı', 'Kanıt türü', 'Temizleme işlemi', 'Kaynak'],
  [25, 51, 14, 20, 18, 60, 26, 25, 83], 'ObservedValueMeanings');
codes.getRange(`F6:F${5 + codeRows.length - 1}`).format.numberFormat = '#,##0';
codes.getRange(`E6:E${5 + codeRows.length - 1}`).format.numberFormat = '@';

title(numeric, 'Sayısal ölçümler ve teknik alanlar', 'J');
numericRows.forEach((row, index) => {
  if (index === 0) return;
  for (const col of [5, 6, 7]) row[col] = row[col] === '' ? null : Number(row[col]);
});
writeTable(numeric, numericRows,
  ['Sütun', 'Açıklama', 'Form', 'Alan türü', 'Resmî aralık', 'Geçerli en küçük', 'Geçerli en büyük', 'Farklı geçerli değer', 'Kaynak'],
  [26, 52, 14, 22, 19, 22, 22, 18, 83], 'NumericFieldMeanings');
numeric.getRange(`I6:I${5 + numericRows.length - 1}`).format.numberFormat = '#,##0';

book.recalculate();
for (const [sheet, range, file] of [
  [overview, 'A1:G31', 'ozet.png'],
  [codes, 'A1:J12', 'kodlar.png'],
  [numeric, 'A1:J12', 'sayisal.png'],
]) {
  const rendered = await book.render({ sheetName: sheet.name, range, scale: 1.4, format: 'png' });
  await fs.writeFile(path.join(outputDir, file), new Uint8Array(await rendered.arrayBuffer()));
}
const check = await book.inspect({ kind: 'table', sheetId: codes.sheetId, range: 'B5:J10', tableMaxRows: 6, tableMaxCols: 9, maxChars: 1200 });
console.log(check.ndjson);
const result = await SpreadsheetFile.exportXlsx(book);
const output = path.join(outputDir, 'NSCH_2023_kod_anlamlari.xlsx');
await result.save(output);
console.log(output);
