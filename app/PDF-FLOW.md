# Automatic PDF: Power Automate setup (one time, about 10 minutes)

When someone presses **Save to SharePoint** on the report page, the Excel goes into
`Report Puller Data/reports` on the AspireCommercial site. This flow sees the new file, has
Microsoft's own converter turn it into a PDF, and saves the PDF next to the Excel. It runs only
when a file arrives, never on a timer. Only standard connectors are used (no premium license).

Microsoft's "Convert file" action only works on files in OneDrive, so the flow makes a temporary
copy in the flow owner's OneDrive, converts it, then deletes the copy.

## Steps

1. Go to make.powerautomate.com, then **Create**, then **Automated cloud flow**.
   Name it `Report Puller – Excel to PDF`.
2. **Trigger:** SharePoint, *When a file is created (properties only)*.
   - Site Address: AspireCommercial
   - Library Name: Documents (Shared Documents)
   - Folder: `/Shared Documents/19 - AI/Chris Grow/Report Puller Data/reports`
3. **Condition:** `File name with extension` *ends with* `.xlsx`. Put the next steps in the **If yes** branch.
4. SharePoint, *Get file content*. Site: AspireCommercial. File Identifier: `Identifier` (from the trigger).
5. OneDrive for Business, *Create file*.
   - Folder Path: `/Report Puller temp` (create this folder in your OneDrive first)
   - File Name: `File name with extension`
   - File Content: `File Content` (from step 4)
6. OneDrive for Business, *Convert file*. File: `Id` (from step 5). Target type: **PDF**.
7. SharePoint, *Create file*.
   - Site: AspireCommercial
   - Folder Path: the same `.../Report Puller Data/reports` folder
   - File Name: expression `replace(triggerOutputs()?['body/{FilenameWithExtension}'], '.xlsx', '.pdf')`
   - File Content: `File content` (from step 6)
8. OneDrive for Business, *Delete file*. File: `Id` (from step 5).
9. **Save**, then test: pull a report on the page, press Save to SharePoint, and check that the
   PDF appears in the reports folder within about a minute.

## Notes
- The PDF follows the Excel's page setup (landscape, fit to one page wide), just like printing from Excel.
- If a step fails, the flow's run history shows which one. The usual cause is that the flow
  owner can't reach the folder.
- Anyone who presses Save to SharePoint needs edit access to the `reports` folder.
