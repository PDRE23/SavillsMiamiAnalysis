"""
Export functionality for lease analysis results.
"""
from typing import Dict, List, Union, Optional
import pandas as pd
import numpy as np
from datetime import datetime
import io
from pathlib import Path
from fpdf import FPDF
import plotly.graph_objects as go
from .validation import validate_export_path

def format_currency(value: Union[int, float]) -> str:
    """Format a number as currency."""
    return f"${value:,.2f}"

def format_percent(value: Union[int, float]) -> str:
    """Format a number as percentage."""
    return f"{value:.2f}%"

def create_excel_report(
    scenarios: List[Dict],
    output_path: Optional[str] = None
) -> Union[bytes, str]:
    """
    Create an Excel report for one or more lease scenarios.
    
    Args:
        scenarios: List of (params, summary, cash_flow) tuples
        output_path: Optional path to save the file
        
    Returns:
        bytes or str: Excel file contents or path if output_path provided
    """
    # Validate path if provided
    if output_path:
        path_obj, errors = validate_export_path(output_path, "excel")
        if errors:
            raise ValueError("Invalid export path:\n" + "\n".join(errors))
        output_path = str(path_obj)
    
    # Create Excel writer
    output = io.BytesIO() if not output_path else output_path
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        workbook = writer.book
        
        # Create formats
        header_format = workbook.add_format({
            'bold': True,
            'font_size': 12,
            'bg_color': '#1B365D',
            'font_color': 'white',
            'border': 1,
            'text_wrap': True,
            'align': 'center',
            'valign': 'vcenter'
        })
        
        currency_format = workbook.add_format({
            'num_format': '$#,##0.00',
            'border': 1
        })
        
        currency_whole_format = workbook.add_format({
            'num_format': '$#,##0',
            'border': 1
        })
        
        percent_format = workbook.add_format({
            'num_format': '0.00%',
            'border': 1
        })
        
        date_format = workbook.add_format({
            'num_format': 'mm/dd/yyyy',
            'border': 1
        })
        
        text_format = workbook.add_format({
            'border': 1,
            'text_wrap': True
        })
        
        # Add comparison sheet if multiple scenarios
        if len(scenarios) > 1:
            comparison_df = pd.DataFrame([s[1] for s in scenarios])
            comparison_sheet = workbook.add_worksheet('Comparison')
            comparison_sheet.set_column('A:Z', 18)  # Set column width
            
            # Write headers
            for col, value in enumerate(comparison_df.columns):
                comparison_sheet.write(0, col, value, header_format)
            
            # Write data with formatting
            for row, values in enumerate(comparison_df.values, start=1):
                for col, value in enumerate(values):
                    if isinstance(value, str) and value.startswith('$'):
                        # Remove $ and convert to float
                        try:
                            num_value = float(value.replace('$', '').replace(',', ''))
                            comparison_sheet.write(row, col, num_value, 
                                currency_whole_format if num_value >= 100 else currency_format)
                        except ValueError:
                            comparison_sheet.write(row, col, value, text_format)
                    elif isinstance(value, (int, float)):
                        if col == 0:  # First column (usually an index)
                            comparison_sheet.write(row, col, value, text_format)
                        else:
                            comparison_sheet.write(row, col, value, 
                                currency_whole_format if value >= 100 else currency_format)
                    else:
                        comparison_sheet.write(row, col, value, text_format)
        
        # Add individual scenario sheets
        for idx, (params, summary, cash_flow) in enumerate(scenarios):
            sheet_name = f"Scenario {idx+1}"
            worksheet = workbook.add_worksheet(sheet_name)
            worksheet.set_column('A:Z', 15)  # Set column width
            
            # Write scenario name and date
            worksheet.merge_range('A1:D1', params['name'], header_format)
            worksheet.write(1, 0, "Start Date", text_format)
            worksheet.write(1, 1, params['start_date'], date_format)
            
            # Write summary section
            worksheet.merge_range('A3:D3', "Summary Metrics", header_format)
            row = 4
            for key, value in summary.items():
                worksheet.write(row, 0, key, text_format)
                if isinstance(value, str) and value.startswith('$'):
                    try:
                        num_value = float(value.replace('$', '').replace(',', ''))
                        worksheet.write_number(row, 1, num_value, 
                            currency_whole_format if num_value >= 100 else currency_format)
                    except ValueError:
                        worksheet.write(row, 1, value, text_format)
                else:
                    worksheet.write(row, 1, value, text_format)
                row += 1
            
            # Write cash flow section
            row += 2
            worksheet.merge_range(row, 0, row, len(cash_flow.columns)-1, 
                                "Annual Cash Flow", header_format)
            row += 1
            
            # Write headers
            for col, column in enumerate(cash_flow.columns):
                worksheet.write(row, col, column, header_format)
            
            # Write data with formatting
            for data_row, values in enumerate(cash_flow.values, start=row+1):
                for col, value in enumerate(values):
                    if isinstance(value, (int, float)):
                        worksheet.write_number(data_row, col, value, 
                            currency_whole_format if abs(value) >= 100 else currency_format)
                    else:
                        worksheet.write(data_row, col, value, text_format)
    
    if output_path:
        return output_path
    else:
        return output.getvalue()

def create_pdf_report(
    scenarios: List[Dict],
    output_path: Optional[str] = None,
    charts: Optional[Dict[str, go.Figure]] = None
) -> Union[bytes, str]:
    """
    Create a PDF report for one or more lease scenarios.
    
    Args:
        scenarios: List of (params, summary, cash_flow) tuples
        output_path: Optional path to save the file
        charts: Optional dict of plotly figures to include
        
    Returns:
        bytes or str: PDF file contents or path if output_path provided
    """
    # Validate path if provided
    if output_path:
        path_obj, errors = validate_export_path(output_path, "pdf")
        if errors:
            raise ValueError("Invalid export path:\n" + "\n".join(errors))
        output_path = str(path_obj)
    
    class LeaseReportPDF(FPDF):
        def header(self):
            """Add header with logo and title."""
            self.image("savills_logo.png", x=10, y=10, w=40)
            self.ln(20)
        
        def footer(self):
            """Add page number."""
            self.set_y(-15)
            self.set_font('Arial', 'I', 8)
            self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')
    
    pdf = LeaseReportPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # Add comparison page if multiple scenarios
    if len(scenarios) > 1:
        pdf.add_page()
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, "Lease Scenario Comparison", ln=True)
        pdf.ln(5)
        
        # Create comparison table
        comparison_data = []
        for params, summary, _ in scenarios:
            row_data = {
                'Scenario': params['name'],
                'Term (mos)': params['term_mos'],
                'RSF': f"{params['sqft']:,}",
                'Total Cost': summary['Total Cost'],
                'NPV': next((v for k, v in summary.items() if 'NPV' in k), 'N/A')
            }
            comparison_data.append(row_data)
        
        df = pd.DataFrame(comparison_data)
        
        # Write table
        pdf.set_font('Arial', 'B', 10)
        col_widths = [40, 20, 30, 40, 40]
        for col, width in zip(df.columns, col_widths):
            pdf.cell(width, 7, str(col), 1, 0, 'C')
        pdf.ln()
        
        pdf.set_font('Arial', '', 10)
        for _, row in df.iterrows():
            for value, width in zip(row, col_widths):
                pdf.cell(width, 7, str(value), 1, 0, 'C')
            pdf.ln()
    
    # Add individual scenario pages
    for params, summary, cash_flow in scenarios:
        pdf.add_page()
        
        # Scenario header
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 10, params['name'], ln=True)
        pdf.set_font('Arial', '', 10)
        pdf.cell(0, 10, f"Lease Type: {params['lease_type']}", ln=True)
        pdf.cell(0, 10, f"Start Date: {params['start_date'].strftime('%m/%d/%Y')}", ln=True)
        pdf.ln(5)
        
        # Summary metrics
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, "Summary Metrics", ln=True)
        pdf.ln(2)
        
        pdf.set_font('Arial', '', 10)
        col_width = pdf.w / 2 - 20
        for key, value in summary.items():
            pdf.cell(col_width, 7, str(key), 1)
            pdf.cell(col_width, 7, str(value), 1)
            pdf.ln()
        
        # Charts
        if charts and params['name'] in charts:
            pdf.add_page()
            pdf.set_font('Arial', 'B', 12)
            pdf.cell(0, 10, "Analysis Charts", ln=True)
            
            # Save chart to temporary file
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
                charts[params['name']].write_image(tmp.name)
                pdf.image(tmp.name, x=10, w=190)
                os.unlink(tmp.name)
        
        # Cash flow table
        pdf.add_page()
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, "Annual Cash Flow", ln=True)
        pdf.ln(2)
        
        # Calculate column widths
        n_cols = len(cash_flow.columns)
        col_width = (pdf.w - 20) / n_cols
        
        # Headers
        pdf.set_font('Arial', 'B', 8)
        for col in cash_flow.columns:
            pdf.cell(col_width, 7, str(col), 1, 0, 'C')
        pdf.ln()
        
        # Data
        pdf.set_font('Arial', '', 8)
        for _, row in cash_flow.iterrows():
            for value in row:
                if isinstance(value, (int, float)):
                    text = f"${value:,.0f}" if abs(value) >= 100 else f"${value:,.2f}"
                else:
                    text = str(value)
                pdf.cell(col_width, 7, text, 1, 0, 'C')
            pdf.ln()
    
    # Save or return
    if output_path:
        pdf.output(output_path)
        return output_path
    else:
        return pdf.output(dest='S').encode('latin1')
