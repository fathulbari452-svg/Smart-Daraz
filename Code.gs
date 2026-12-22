function doPost(e) {
  try {
    var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
    var data = JSON.parse(e.postData.contents);

    // Append row matching exact columns of cleaned_sales_data.csv (27 columns)
    sheet.appendRow([
      data['Order ID'] || '',
      data['Order Date'] || '',
      data['Customer ID'] || 'C-NEW',
      data['Customer Name'] || '',
      data['Product ID'] || '',
      data['Product Name'] || '',
      data['Product Category'] || '',
      data['Branch'] || '',
      data['City'] || '',
      data['Quantity Sold'] || 0,
      data['Unit Cost'] || 0,
      data['Selling Price'] || 0,
      data['Discount Percentage'] || 0,
      data['Payment Method'] || 'Cash',
      data['Order Status'] || 'Completed',
      data['Salesperson'] || 'Dashboard Entry',
      data['Available Stock'] || 0,
      data['Reorder Level'] || 15,
      data['Gross Sales'] || 0,
      data['Discount Amount'] || 0,
      data['Net Revenue'] || 0,
      data['Total Cost'] || 0,
      data['Gross Profit'] || 0,
      data['Profit Margin'] || 0,
      data['Order Month'] || '',
      data['Order Year'] || '',
      data['Order Quarter'] || ''
    ]);

    return ContentService.createTextOutput(
      JSON.stringify({ status: 'success', message: 'Order saved to Google Sheet!' })
    ).setMimeType(ContentService.MimeType.JSON);

  } catch (err) {
    return ContentService.createTextOutput(
      JSON.stringify({ status: 'error', message: err.toString() })
    ).setMimeType(ContentService.MimeType.JSON);
  }
}

function doGet(e) {
  return ContentService.createTextOutput("SmartDaraz Google Apps Script API is Active!");
}
