from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from datetime import datetime
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
import cv2
import io

class PDFReportGenerator:
    """PDF Report Generator"""
    
    def __init__(self, output_dir: str = "reports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.styles = getSampleStyleSheet()
        
        # Create custom styles
        if 'CustomTitle' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='CustomTitle',
                parent=self.styles['Title'],
                fontSize=24,
                spaceAfter=30,
                alignment=1  # Center alignment
            ))
        
        if 'CustomHeading1' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='CustomHeading1',
                parent=self.styles['Heading1'],
                fontSize=16,
                spaceAfter=12,
                textColor=colors.HexColor('#D97706')  # Amber color
            ))
        
        if 'CustomFooter' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='CustomFooter',
                fontSize=9,
                textColor=colors.grey,
                alignment=1
            ))
    
    def generate_detection_report(self, detection_data: dict, entry_id: str) -> str:
        """Generate single detection report"""
        
        # Create filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"cow_detection_report_{timestamp}_{entry_id}.pdf"
        filepath = self.output_dir / filename
        
        # Create PDF document
        doc = SimpleDocTemplate(str(filepath), pagesize=A4)
        story = []
        
        # Title
        story.append(Paragraph("Cattle Monitoring System", self.styles['CustomTitle']))
        story.append(Paragraph("Cow Detection Report", 
                             ParagraphStyle(name='Subtitle', 
                                          parent=self.styles['Normal'],
                                          fontSize=18,
                                          textColor=colors.HexColor('#92400E'),
                                          alignment=1,
                                          spaceAfter=20)))
        
        # Basic information
        story.append(Paragraph(f"Report Date: {datetime.now().strftime('%B %d, %Y %H:%M:%S')}", 
                             self.styles['Normal']))
        story.append(Paragraph(f"File Name: {detection_data['filename']}", 
                             self.styles['Normal']))
        story.append(Paragraph(f"Report ID: {entry_id}", 
                             self.styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Detection Statistics
        story.append(Paragraph("Detection Statistics", self.styles['CustomHeading1']))
        
        # Calculate additional statistics
        detection_efficiency = 0
        if detection_data['total_objects'] > 0:
            detection_efficiency = (detection_data['cow_count'] / detection_data['total_objects']) * 100
        
        avg_box_area = 0
        if detection_data['cow_count'] > 0:
            total_area = sum(box['width'] * box['height'] for box in detection_data['bounding_boxes'])
            avg_box_area = total_area / detection_data['cow_count']
        
        image_area = detection_data['image_size']['width'] * detection_data['image_size']['height']
        coverage_percentage = 0
        if detection_data['cow_count'] > 0 and image_area > 0:
            total_detection_area = sum(box['width'] * box['height'] for box in detection_data['bounding_boxes'])
            coverage_percentage = (total_detection_area / image_area) * 100
        
        stats_data = [
            ["Metric", "Value"],
            ["Cows Detected", f"{detection_data['cow_count']}"],
            ["Total Objects", f"{detection_data['total_objects']}"],
            ["Detection Efficiency", f"{detection_efficiency:.1f}%"],
            ["Processing Time", f"{detection_data['processing_time']} sec"],
            ["Average Confidence", f"{detection_data['average_confidence']:.3f}"],
            ["Image Resolution", f"{detection_data['image_size']['width']} × {detection_data['image_size']['height']}"],
            ["Average Detection Area", f"{avg_box_area:.0f} px²"],
            ["Image Coverage", f"{coverage_percentage:.1f}%"],
            ["Confidence Threshold", "0.25"]
        ]
        
        stats_table = Table(stats_data, colWidths=[2.8*inch, 2.2*inch])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#F59E0B')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#FFFBEB')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#D97706')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#FEF3C7')])
        ]))
        
        story.append(stats_table)
        story.append(Spacer(1, 25))
        
        # Bounding Box Details
        if detection_data['cow_count'] > 0:
            story.append(Paragraph("Detection Details", self.styles['CustomHeading1']))
            
            boxes_data = [["#", "X1", "Y1", "X2", "Y2", "Confidence", "Area"]]
            
            for i, box in enumerate(detection_data['bounding_boxes'], 1):
                box_area = box['width'] * box['height']
                boxes_data.append([
                    str(i),
                    f"{box['x1']:.0f}",
                    f"{box['y1']:.0f}",
                    f"{box['x2']:.0f}",
                    f"{box['y2']:.0f}",
                    f"{box['confidence']:.3f}",
                    f"{box_area:.0f} px²"
                ])
            
            boxes_table = Table(boxes_data, colWidths=[0.4*inch, 0.7*inch, 0.7*inch, 
                                                      0.7*inch, 0.7*inch, 0.9*inch, 1.0*inch])
            boxes_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#92400E')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('GRID', (0, 0), (-1, -1), 0.3, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#FEF3C7'), colors.white])
            ]))
            
            story.append(boxes_table)
            story.append(Spacer(1, 25))
        
        # Analysis Summary
        story.append(Spacer(1, 30))
        story.append(Paragraph("Summary Analysis", self.styles['CustomHeading1']))
        
        summary_text = ""
        if detection_data['cow_count'] == 0:
            summary_text = "No cows were detected in the provided image."
        elif detection_data['cow_count'] == 1:
            summary_text = f"A single cow was detected with {detection_data['average_confidence']:.1%} average confidence."
        else:
            summary_text = (f"{detection_data['cow_count']} cows were detected with an average confidence of "
                          f"{detection_data['average_confidence']:.1%}. The detection process took "
                          f"{detection_data['processing_time']} seconds.")
            
            if coverage_percentage > 30:
                summary_text += " High density detection with significant image coverage."
            elif coverage_percentage > 10:
                summary_text += " Moderate density detection."
            else:
                summary_text += " Low density detection."
        
        story.append(Paragraph(summary_text, self.styles['Normal']))
        
        # Footer
        story.append(Spacer(1, 30))
        story.append(Paragraph(f"Generated by Cattle Monitoring System v1.0", 
                             self.styles['CustomFooter']))
        story.append(Paragraph(f"Detection performed using YOLOv8 neural network", 
                             self.styles['CustomFooter']))
        
        # Build PDF
        doc.build(story)
        
        return str(filepath)
    
    def generate_statistics_report(self, statistics: dict) -> str:
        """Generate comprehensive statistics report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"statistics_report_{timestamp}.pdf"
        filepath = self.output_dir / filename
        
        doc = SimpleDocTemplate(str(filepath), pagesize=A4)
        story = []
        
        # Title
        story.append(Paragraph("Cattle Monitoring System", self.styles['CustomTitle']))
        story.append(Paragraph("Comprehensive Statistics Report", 
                             ParagraphStyle(name='Subtitle', 
                                          parent=self.styles['Normal'],
                                          fontSize=18,
                                          textColor=colors.HexColor('#92400E'),
                                          alignment=1,
                                          spaceAfter=20)))
        
        story.append(Paragraph(f"Report Period: {datetime.now().strftime('%B %d, %Y')}", 
                             self.styles['Normal']))
        story.append(Spacer(1, 25))
        
        # Overall Statistics
        story.append(Paragraph("System Performance Overview", self.styles['CustomHeading1']))
        
        # Calculate additional statistics
        if statistics['total_processed'] > 0:
            detection_rate = (statistics['total_cows_detected'] / 
                            (statistics['total_processed'] * max(1, statistics['max_cows_in_image']))) * 100
        else:
            detection_rate = 0
        
        stats_data = [
            ["Performance Metric", "Value"],
            ["Total Images Processed", f"{statistics['total_processed']}"],
            ["Total Cows Detected", f"{statistics['total_cows_detected']}"],
            ["Average Cows per Image", f"{statistics['average_cows_per_image']:.2f}"],
            ["Maximum in Single Image", f"{statistics['max_cows_in_image']}"],
            ["Minimum in Single Image", f"{statistics['min_cows_in_image']}"],
            ["Detection Rate", f"{detection_rate:.1f}%"],
            ["Average Processing Time", f"{statistics['average_processing_time']:.3f} sec"],
            ["Total Processing Time", f"{statistics['total_processing_time']:.1f} sec"]
        ]
        
        stats_table = Table(stats_data, colWidths=[3.2*inch, 2.2*inch])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#92400E')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#FFFBEB')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#D97706')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#FEF3C7')])
        ]))
        
        story.append(stats_table)
        story.append(Spacer(1, 25))
        
        # Efficiency Analysis
        story.append(Paragraph("Efficiency Analysis", self.styles['CustomHeading1']))
        
        efficiency_text = ""
        if statistics['total_processed'] > 0:
            if detection_rate > 80:
                efficiency_text = "Excellent detection efficiency. System is performing optimally."
            elif detection_rate > 60:
                efficiency_text = "Good detection efficiency. System is performing well."
            elif detection_rate > 40:
                efficiency_text = "Moderate detection efficiency. Consider reviewing detection parameters."
            else:
                efficiency_text = "Low detection efficiency. System may require calibration."
        else:
            efficiency_text = "No data available for efficiency analysis."
        
        story.append(Paragraph(efficiency_text, 
                             ParagraphStyle(name='Analysis',
                                          parent=self.styles['Normal'],
                                          fontSize=10,
                                          textColor=colors.darkblue,
                                          spaceAfter=15)))
        
        # Recent Activity
        if statistics.get('most_recent'):
            story.append(Paragraph("Most Recent Detection", self.styles['CustomHeading1']))
            
            recent = statistics['most_recent']
            recent_date = datetime.fromisoformat(recent['timestamp']).strftime('%B %d, %Y %H:%M')
            
            recent_data = [
                ["Metric", "Value"],
                ["File Name", recent['filename'][:30] + "..." if len(recent['filename']) > 30 else recent['filename']],
                ["Date & Time", recent_date],
                ["Cows Detected", f"{recent['cow_count']}"],
                ["Processing Time", f"{recent['processing_time']} sec"],
                ["Average Confidence", f"{recent['average_confidence']:.3f}"]
            ]
            
            recent_table = Table(recent_data, colWidths=[2*inch, 3*inch])
            recent_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#F59E0B')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('GRID', (0, 0), (-1, -1), 0.3, colors.grey)
            ]))
            
            story.append(recent_table)
        
        # Recommendations
        story.append(Spacer(1, 25))
        story.append(Paragraph("System Recommendations", self.styles['CustomHeading1']))
        
        recommendations = [
            "• Regularly update the neural network model for improved accuracy",
            "• Monitor confidence thresholds and adjust based on environmental conditions",
            "• Maintain consistent image quality and lighting conditions",
            "• Review detection performance monthly and recalibrate if needed",
            "• Keep system software and dependencies up to date"
        ]
        
        for rec in recommendations:
            story.append(Paragraph(rec, 
                                 ParagraphStyle(name='Bullet',
                                              parent=self.styles['Normal'],
                                              fontSize=10,
                                              leftIndent=20,
                                              spaceAfter=5)))
        
        # Footer
        story.append(Spacer(1, 40))
        story.append(Paragraph("This report was generated automatically by the Cattle Monitoring System", 
                             self.styles['CustomFooter']))
        story.append(Paragraph(f"Report ID: STATS_{timestamp}", 
                             self.styles['CustomFooter']))
        
        doc.build(story)
        
        return str(filepath)