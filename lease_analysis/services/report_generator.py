import pandas as pd
import numpy as np
from fpdf import FPDF
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import io
import base64
from PIL import Image
import tempfile
import os

class AdvancedReportGenerator:
    """Advanced report generator for professional real estate analysis reports"""
    
    def __init__(self):
        self.pdf = None
        self.current_y = 0
        self.page_width = 210
        self.page_height = 297
        self.margin = 20
    
    def generate_comprehensive_report(self, analysis_results, scenario_name, report_type="pdf"):
        """Generate comprehensive analysis report"""
        if report_type.lower() == "pdf":
            return self._generate_pdf_report(analysis_results, scenario_name)
        elif report_type.lower() == "excel":
            return self._generate_excel_report(analysis_results, scenario_name)
        else:
            raise ValueError("Report type must be 'pdf' or 'excel'")
    
    def _generate_pdf_report(self, analysis_results, scenario_name):
        """Generate comprehensive PDF report"""
        self.pdf = FPDF()
        self.pdf.add_page()
        
        # Header
        self._add_header(scenario_name)
        
        # Executive Summary
        self._add_executive_summary(analysis_results)
        
        # Detailed Analysis
        self._add_detailed_analysis(analysis_results)
        
        # Financial Metrics
        self._add_financial_metrics(analysis_results)
        
        # Risk Analysis
        if 'risk_analysis' in analysis_results:
            self._add_risk_analysis(analysis_results['risk_analysis'])
        
        # Market Data
        if 'market_data' in analysis_results:
            self._add_market_data(analysis_results['market_data'])
        
        # Recommendations
        self._add_recommendations(analysis_results)
        
        # Appendices
        self._add_appendices(analysis_results)
        
        return self.pdf
    
    def _add_header(self, scenario_name):
        """Add professional header to report"""
        self.pdf.set_font('Arial', 'B', 20)
        self.pdf.cell(0, 15, 'Advanced Property Analysis Report', ln=True, align='C')
        self.pdf.set_font('Arial', '', 14)
        self.pdf.cell(0, 10, f'Scenario: {scenario_name}', ln=True, align='C')
        self.pdf.cell(0, 10, f'Generated: {datetime.now().strftime("%B %d, %Y")}', ln=True, align='C')
        self.pdf.ln(10)
    
    def _add_executive_summary(self, analysis_results):
        """Add executive summary section"""
        self.pdf.set_font('Arial', 'B', 16)
        self.pdf.cell(0, 10, 'Executive Summary', ln=True)
        self.pdf.set_font('Arial', '', 12)
        
        # Key findings
        if 'lease_results' in analysis_results:
            lease = analysis_results['lease_results']
            self.pdf.cell(0, 8, f'Total Lease Cost: ${lease["total_cost"]:,.0f}', ln=True)
            self.pdf.cell(0, 8, f'Average Effective Rent: ${lease["avg_effective_rent"]:.2f}/SF/yr', ln=True)
        
        if 'purchase_results' in analysis_results:
            purchase = analysis_results['purchase_results']
            self.pdf.cell(0, 8, f'Total Investment: ${purchase["total_investment"]:,.0f}', ln=True)
            if purchase.get('irr'):
                self.pdf.cell(0, 8, f'IRR: {purchase["irr"]:.2f}%', ln=True)
        
        if 'recommendation' in analysis_results:
            self.pdf.cell(0, 8, f'Recommendation: {analysis_results["recommendation"]}', ln=True)
        
        self.pdf.ln(10)
    
    def _add_detailed_analysis(self, analysis_results):
        """Add detailed analysis section"""
        self.pdf.set_font('Arial', 'B', 16)
        self.pdf.cell(0, 10, 'Detailed Analysis', ln=True)
        self.pdf.set_font('Arial', '', 12)
        
        if 'lease_results' in analysis_results:
            self.pdf.cell(0, 8, 'Lease Analysis:', ln=True)
            lease = analysis_results['lease_results']
            self.pdf.cell(0, 8, f'  - Term: {lease.get("term_mos", "N/A")} months', ln=True)
            self.pdf.cell(0, 8, f'  - Square Footage: {lease.get("sqft", "N/A"):,.0f} SF', ln=True)
            self.pdf.cell(0, 8, f'  - Base Rent: ${lease.get("base_rent", 0):.2f}/SF/yr', ln=True)
            self.pdf.cell(0, 8, f'  - NPV: ${lease.get("npv", 0):,.0f}', ln=True)
        
        if 'purchase_results' in analysis_results:
            self.pdf.cell(0, 8, 'Purchase Analysis:', ln=True)
            purchase = analysis_results['purchase_results']
            self.pdf.cell(0, 8, f'  - Purchase Price: ${purchase.get("purchase_price", 0):,.0f}', ln=True)
            self.pdf.cell(0, 8, f'  - Down Payment: ${purchase.get("total_investment", 0):,.0f}', ln=True)
            if purchase.get('irr'):
                self.pdf.cell(0, 8, f'  - IRR: {purchase["irr"]:.2f}%', ln=True)
            self.pdf.cell(0, 8, f'  - NPV: ${purchase.get("npv", 0):,.0f}', ln=True)
        
        self.pdf.ln(10)
    
    def _add_financial_metrics(self, analysis_results):
        """Add financial metrics section"""
        self.pdf.set_font('Arial', 'B', 16)
        self.pdf.cell(0, 10, 'Financial Metrics', ln=True)
        self.pdf.set_font('Arial', '', 12)
        
        # Create metrics table
        metrics_data = []
        
        if 'lease_results' in analysis_results:
            lease = analysis_results['lease_results']
            metrics_data.extend([
                ['Lease Metrics', ''],
                ['Total Cost', f"${lease['total_cost']:,.0f}"],
                ['Avg Effective Rent', f"${lease['avg_effective_rent']:.2f}/SF/yr"],
                ['NPV', f"${lease['npv']:,.0f}"],
                ['', '']
            ])
        
        if 'purchase_results' in analysis_results:
            purchase = analysis_results['purchase_results']
            metrics_data.extend([
                ['Purchase Metrics', ''],
                ['Total Investment', f"${purchase['total_investment']:,.0f}"],
                ['IRR', f"{purchase['irr']:.2f}%" if purchase.get('irr') else 'N/A'],
                ['NPV', f"${purchase['npv']:,.0f}"],
                ['Cash-on-Cash', f"{purchase['cash_on_cash']:.2f}%"],
                ['', '']
            ])
        
        # Add comparison metrics
        if 'lease_npv' in analysis_results and 'purchase_npv' in analysis_results:
            metrics_data.extend([
                ['Comparison Metrics', ''],
                ['Lease NPV', f"${analysis_results['lease_npv']:,.0f}"],
                ['Purchase NPV', f"${analysis_results['purchase_npv']:,.0f}"],
                ['NPV Difference', f"${analysis_results['npv_difference']:,.0f}"],
                ['Break-even Year', f"Year {analysis_results['break_even_year']}" if analysis_results.get('break_even_year') else 'N/A']
            ])
        
        # Create table
        for row in metrics_data:
            self.pdf.cell(80, 8, row[0], border=1)
            self.pdf.cell(80, 8, row[1], border=1, ln=True)
        
        self.pdf.ln(10)
    
    def _add_risk_analysis(self, risk_data):
        """Add risk analysis section"""
        self.pdf.set_font('Arial', 'B', 16)
        self.pdf.cell(0, 10, 'Risk Analysis', ln=True)
        self.pdf.set_font('Arial', '', 12)
        
        if 'monte_carlo_results' in risk_data:
            mc_results = risk_data['monte_carlo_results']
            self.pdf.cell(0, 8, f'Monte Carlo Simulation Results (10,000 iterations):', ln=True)
            self.pdf.cell(0, 8, f'  - Mean NPV: ${mc_results["npv"].mean():,.0f}', ln=True)
            self.pdf.cell(0, 8, f'  - Standard Deviation: ${mc_results["npv"].std():,.0f}', ln=True)
            self.pdf.cell(0, 8, f'  - 5th Percentile: ${mc_results["npv"].quantile(0.05):,.0f}', ln=True)
            self.pdf.cell(0, 8, f'  - 95th Percentile: ${mc_results["npv"].quantile(0.95):,.0f}', ln=True)
            self.pdf.cell(0, 8, f'  - Probability of Loss: {(mc_results["npv"] < 0).mean()*100:.1f}%', ln=True)
        
        self.pdf.ln(10)
    
    def _add_market_data(self, market_data):
        """Add market data section"""
        self.pdf.set_font('Arial', 'B', 16)
        self.pdf.cell(0, 10, 'Market Data', ln=True)
        self.pdf.set_font('Arial', '', 12)
        
        self.pdf.cell(0, 8, f'Cap Rate: {market_data.get("cap_rate", "N/A")}%', ln=True)
        self.pdf.cell(0, 8, f'Vacancy Rate: {market_data.get("vacancy_rate", "N/A")}%', ln=True)
        self.pdf.cell(0, 8, f'Interest Rate: {market_data.get("interest_rates", {}).get("commercial_real_estate", "N/A")}%', ln=True)
        self.pdf.cell(0, 8, f'Inflation Rate: {market_data.get("inflation_rate", "N/A")}%', ln=True)
        
        self.pdf.ln(10)
    
    def _add_recommendations(self, analysis_results):
        """Add recommendations section"""
        self.pdf.set_font('Arial', 'B', 16)
        self.pdf.cell(0, 10, 'Recommendations', ln=True)
        self.pdf.set_font('Arial', '', 12)
        
        if 'recommendation' in analysis_results:
            self.pdf.cell(0, 8, analysis_results['recommendation'], ln=True)
        
        # Add additional recommendations based on analysis
        if 'lease_npv' in analysis_results and 'purchase_npv' in analysis_results:
            if analysis_results['purchase_npv'] > analysis_results['lease_npv']:
                self.pdf.cell(0, 8, 'Purchase appears more favorable based on NPV analysis.', ln=True)
                if analysis_results.get('break_even_year') and analysis_results['break_even_year'] <= 5:
                    self.pdf.cell(0, 8, 'Quick break-even period supports purchase decision.', ln=True)
            else:
                self.pdf.cell(0, 8, 'Lease appears more favorable based on NPV analysis.', ln=True)
        
        self.pdf.ln(10)
    
    def _add_appendices(self, analysis_results):
        """Add appendices with detailed data"""
        self.pdf.add_page()
        self.pdf.set_font('Arial', 'B', 16)
        self.pdf.cell(0, 10, 'Appendices', ln=True)
        
        # Add detailed cash flow tables
        if 'lease_results' in analysis_results and 'detailed_analysis' in analysis_results['lease_results']:
            self.pdf.set_font('Arial', 'B', 14)
            self.pdf.cell(0, 10, 'Appendix A: Lease Cash Flow Analysis', ln=True)
            self.pdf.set_font('Arial', '', 10)
            
            # Add lease cash flow table
            lease_df = analysis_results['lease_results']['detailed_analysis']
            self._add_dataframe_to_pdf(lease_df, 'Lease Cash Flows')
        
        if 'purchase_results' in analysis_results and 'detailed_analysis' in analysis_results['purchase_results']:
            self.pdf.set_font('Arial', 'B', 14)
            self.pdf.cell(0, 10, 'Appendix B: Purchase Cash Flow Analysis', ln=True)
            self.pdf.set_font('Arial', '', 10)
            
            # Add purchase cash flow table
            purchase_df = analysis_results['purchase_results']['detailed_analysis']
            self._add_dataframe_to_pdf(purchase_df, 'Purchase Cash Flows')
    
    def _add_dataframe_to_pdf(self, df, title):
        """Add dataframe to PDF as table"""
        self.pdf.cell(0, 8, title, ln=True)
        
        # Add headers
        headers = df.columns.tolist()
        col_width = 170 / len(headers)  # 170mm available width
        
        for header in headers:
            self.pdf.cell(col_width, 8, str(header), border=1)
        self.pdf.ln()
        
        # Add data rows
        for _, row in df.iterrows():
            for value in row:
                self.pdf.cell(col_width, 8, str(f"{value:,.0f}" if isinstance(value, (int, float)) else value), border=1)
            self.pdf.ln()
        
        self.pdf.ln(10)
    
    def _generate_excel_report(self, analysis_results, scenario_name):
        """Generate comprehensive Excel report"""
        output = io.BytesIO()
        
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            workbook = writer.book
            
            # Create formats
            header_format = workbook.add_format({
                'bold': True,
                'font_size': 14,
                'bg_color': '#1B365D',
                'font_color': 'white',
                'border': 1
            })
            
            metric_format = workbook.add_format({
                'font_size': 12,
                'border': 1,
                'num_format': '#,##0'
            })
            
            currency_format = workbook.add_format({
                'font_size': 12,
                'border': 1,
                'num_format': '$#,##0'
            })
            
            percent_format = workbook.add_format({
                'font_size': 12,
                'border': 1,
                'num_format': '0.00%'
            })
            
            # Summary Sheet
            summary_sheet = workbook.add_worksheet('Executive Summary')
            summary_sheet.write(0, 0, 'Advanced Property Analysis Report', header_format)
            summary_sheet.write(1, 0, f'Scenario: {scenario_name}')
            summary_sheet.write(2, 0, f'Generated: {datetime.now().strftime("%B %d, %Y")}')
            
            # Add key metrics
            row = 5
            if 'lease_results' in analysis_results:
                lease = analysis_results['lease_results']
                summary_sheet.write(row, 0, 'Lease Analysis', header_format)
                row += 1
                summary_sheet.write(row, 0, 'Total Cost')
                summary_sheet.write(row, 1, lease['total_cost'], currency_format)
                row += 1
                summary_sheet.write(row, 0, 'Average Effective Rent')
                summary_sheet.write(row, 1, lease['avg_effective_rent'], currency_format)
                row += 1
                summary_sheet.write(row, 0, 'NPV')
                summary_sheet.write(row, 1, lease['npv'], currency_format)
                row += 2
            
            if 'purchase_results' in analysis_results:
                purchase = analysis_results['purchase_results']
                summary_sheet.write(row, 0, 'Purchase Analysis', header_format)
                row += 1
                summary_sheet.write(row, 0, 'Total Investment')
                summary_sheet.write(row, 1, purchase['total_investment'], currency_format)
                row += 1
                if purchase.get('irr'):
                    summary_sheet.write(row, 0, 'IRR')
                    summary_sheet.write(row, 1, purchase['irr']/100, percent_format)
                    row += 1
                summary_sheet.write(row, 0, 'NPV')
                summary_sheet.write(row, 1, purchase['npv'], currency_format)
                row += 1
                summary_sheet.write(row, 0, 'Cash-on-Cash')
                summary_sheet.write(row, 1, purchase['cash_on_cash']/100, percent_format)
                row += 2
            
            # Comparison Sheet
            if 'lease_npv' in analysis_results and 'purchase_npv' in analysis_results:
                comparison_sheet = workbook.add_worksheet('Comparison Analysis')
                comparison_sheet.write(0, 0, 'Lease vs Purchase Comparison', header_format)
                
                comparison_data = [
                    ['Metric', 'Lease', 'Purchase', 'Difference'],
                    ['NPV', analysis_results['lease_npv'], analysis_results['purchase_npv'], 
                     analysis_results['purchase_npv'] - analysis_results['lease_npv']],
                    ['Break-even Year', 'N/A', analysis_results.get('break_even_year', 'N/A'), 'N/A']
                ]
                
                for i, row_data in enumerate(comparison_data):
                    for j, value in enumerate(row_data):
                        if i == 0:
                            comparison_sheet.write(i+1, j, value, header_format)
                        elif j > 0 and isinstance(value, (int, float)):
                            comparison_sheet.write(i+1, j, value, currency_format)
                        else:
                            comparison_sheet.write(i+1, j, value)
            
            # Detailed Analysis Sheets
            if 'lease_results' in analysis_results and 'detailed_analysis' in analysis_results['lease_results']:
                lease_df = analysis_results['lease_results']['detailed_analysis']
                lease_df.to_excel(writer, sheet_name='Lease Analysis', index=False)
            
            if 'purchase_results' in analysis_results and 'detailed_analysis' in analysis_results['purchase_results']:
                purchase_df = analysis_results['purchase_results']['detailed_analysis']
                purchase_df.to_excel(writer, sheet_name='Purchase Analysis', index=False)
            
            # Risk Analysis Sheet
            if 'risk_analysis' in analysis_results and 'monte_carlo_results' in analysis_results['risk_analysis']:
                risk_df = analysis_results['risk_analysis']['monte_carlo_results']
                risk_df.to_excel(writer, sheet_name='Risk Analysis', index=False)
            
            # Market Data Sheet
            if 'market_data' in analysis_results:
                market_sheet = workbook.add_worksheet('Market Data')
                market_data = analysis_results['market_data']
                
                market_sheet.write(0, 0, 'Market Indicators', header_format)
                row = 1
                for key, value in market_data.items():
                    if isinstance(value, dict):
                        market_sheet.write(row, 0, key, header_format)
                        row += 1
                        for sub_key, sub_value in value.items():
                            market_sheet.write(row, 0, sub_key)
                            market_sheet.write(row, 1, sub_value)
                            row += 1
                        row += 1
                    else:
                        market_sheet.write(row, 0, key)
                        market_sheet.write(row, 1, value)
                        row += 1
        
        return output.getvalue()
    
    def create_chart_image(self, fig, filename="chart.png"):
        """Convert plotly figure to image for PDF inclusion"""
        try:
            # Save chart as image
            fig.write_image(filename)
            return filename
        except:
            return None 