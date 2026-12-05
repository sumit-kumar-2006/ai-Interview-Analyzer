# Review Notes – CLOTHERP Project Report

## (a) Problems Found in the Original PDF
1. **Cover Page & Front Matter**:
   - Missing Enrollment Number, Semester, College Logo, and University Logo on the cover page.
   - Page numbering started from Page 1 on the cover page instead of starting on the main report.
   - Certificate and Acknowledgement were numbered as Chapters `1.` and `2.` with Arabic page numbers instead of unnumbered front pages with Roman numerals (`i, ii, iii`).
   - Missing Student Declaration page, and missing Date/Place on Acknowledgement.
   - Principal In-Charge's name had inconsistent spelling (`Prof. DevrajSinh Jadav` vs `Prof. Devrajsinh Jadav`).
2. **Index / Navigation**:
   - Index was typed manually without sub-sections, List of Figures, or List of Tables.
3. **Diagrams**:
   - Figure 3.1 (System Architecture): Arrow labels (`HTTPS / JSON + JWT`, `EF Core LINQ/SQL`) overlapped box titles and text was too small.
   - Figure 3.2 (Business Workflow): 6 workflow boxes overlapped and the last box was clipped at the right edge.
   - Figure 9.1 (ER Diagram): Arrows pointed to wrong tables, `1:N` cardinality was missing, and `SaleItems` and `PurchaseItems` were merged into a single box.
   - Missing standard BCA diagrams: Use Case diagram, DFD Level 0, DFD Level 1, and Sales & GST Billing flowchart.
4. **Layout & Formatting**:
   - Heading `9.2 Core Functional Modules` sat orphaned at the bottom of page 11.
   - Pages 14–16 had large half-empty gaps due to inconsistent image sizing.
   - Body text used full justification causing wide word-spacing gaps.
   - Folder structure (page 10) had broken box-drawing characters (`■■■`) and mid-word line breaks (`D bSeeder`, `deductio n`).
5. **Screenshots**:
   - Mixed sizes, dark/dim backgrounds, cropped views (Figure 10.3), visible browser address bar and cut bottom (Figure 10.4), and empty form fields with unreadable header text (Figure 10.8).
   - Login screenshot showed `Development Demo Access` without a note explaining it is for local testing only.
   - In `D:\Cloth-ERP\Documentation\assets\screenshots\`, files `05_inventory.png` through `20_pipeline.png` all captured an `HTTP 403 Forbidden – Access Restricted` page instead of their respective modules.
6. **Content & Language**:
   - Missing standard BCA chapters: Abstract, Introduction, Problem Definition, Objectives, SDLC Model, Data Dictionary (all columns of the 7 tables), Input/Output Design, System Testing (15+ test cases), Implementation Notes, and Conclusion.
   - Overview/Scope claimed full double-entry accounting and unified persistence without clarifying that Journal Vouchers and Production BOMs use browser `localStorage` at prototype level.
   - Mixed US/UK spelling (`Colors` vs `fulfilment`) and mixed `Honours` / `Hons.`.
   - References lacked a uniform citation style, access dates, and standard reference books.

---

## (b) What Was Fixed in `CLOTHERP_Project_Report.docx`
1. **Document Structure & Word Fields**:
   - Applied A4 page setup with 3.5 cm left binding margin and 2.5 cm top/right/bottom margins.
   - Configured 3 separate Word sections: Cover Page (no header/footer), Front Matter (Roman numerals `i`–`viii`), and Main Report (Arabic numerals starting at `1`).
   - Added real Word fields for `PAGE`, `TOC` (Heading 1 & 2), `List of Figures`, and `List of Tables`, all updated via Microsoft Word.
   - Added Declaration and Abstract pages, Date/Place on Acknowledgement, and standardised `Prof. Devrajsinh Jadav` everywhere.
2. **Diagrams (300 DPI, Blue & White)**:
   - Redrew System Architecture, Business Workflow, and ER Diagram (7 separate tables with `PK`, `FK`, `UQ`, and `1:N` labels).
   - Added Use Case Diagram, DFD Level 0, DFD Level 1, and Sales & GST Billing Flowchart.
3. **Typography, Tables & Layout**:
   - Formatted body text in Times New Roman 12 pt, 1.5 line spacing, 6 pt space after, left-aligned; Heading 1 in 16 pt bold ALL CAPS with `#1F3864` underline and new page per chapter; `keep_with_next` on all headings and table captions.
   - Formatted all tables with `#1F3864` header rows, repeating headers across pages, light grey borders, 0.1 cm cell padding, 11 pt text (10.5 pt for Data Dictionary/Folder Structure, 9.5 pt for Test Cases), and `cantSplit` rows.
   - Rebuilt the Folder Structure as a clean 2-column table (`File / Folder | Purpose`) with `Consolas` filenames.
4. **Content, Spelling & Language**:
   - Added all missing BCA chapters: Abstract, Introduction, Problem Definition, Objectives, SDLC Model (Iterative & Incremental), Input/Output Design, Data Dictionary (7 tables), Implementation Notes (2 code snippets with explanations), System Testing (16 test cases), Conclusion, and IEEE-style Bibliography (including 3 books on ASP.NET Core and ERP).
   - Made Overview and Scope honest: clearly separated SQL Server core tables from `localStorage` prototype modules.
   - Standardised Indian/British spelling (`Colour`, `Fulfilment`, `Centralised`, `Cancelled`) and used `BCA (Honours)` on the cover and `BCA (Hons.)` in the running header.
   - Rewrote all prose in simple, clear English with technical terms explained in brackets on first use.
   - Placed the 4 clean 15 cm screenshots (`01_index.png`, `02_login.png`, `03_dashboard.png`, `04_products.png`) with thin borders and captions below, plus a testing-only note for `Development Demo Access`.

---

## (c) What You Must Do Yourself Before Final Submission
1. **Fill Yellow-Highlighted `[TO BE FILLED BY STUDENT]` Placeholders**:
   - **Cover Page**: Add your College Logo and University Logo, Enrollment Number, and Semester.
   - **Certificate Page**: Add your Enrollment Number and Date, then collect signatures from **Prof. Anjali Nimavat** (Guide), **Prof. Devrajsinh Jadav** (Principal In-Charge), and the **External Examiner**, plus the **College Seal**.
   - **Declaration & Acknowledgement Pages**: Add your Enrollment Number and Date, and sign the Declaration page.
2. **Retake Clean Full-Page Screenshots (15 cm wide, no browser address bar)** and replace the yellow placeholders in **Section 8.1**:
   - `colors.html` (Fabric Colours Master – full page, no browser bar)
   - `inventory.html` (Inventory Stock Hub – log in as a role with `inventory.view` permission so it does not show HTTP 403)
   - `sale-details.html` (Sale Order Details & GST Breakdown – full page)
   - `journal-entries.html` (Double-Entry Journal Vouchers – clear contrast)
   - `profile.html` (User Profile & Session Log – fill in sample staff profile details before capturing)
3. **Final Check in MS Word**:
   - After inserting the retaken screenshots, right-click the **Table of Contents**, **List of Figures**, and **List of Tables** and choose **Update Field → Update entire table** so page numbers stay accurate.
