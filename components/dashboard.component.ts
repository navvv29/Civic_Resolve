import { Component, OnInit } from '@angular/core';
import { Complaint, Comment } from '../models/complaint.model';
import { ReportService } from '../services/report.service';

@Component({
  selector: 'app-dashboard',
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.css'],
})
export class DashboardComponent implements OnInit {
  complaints: Complaint[] = [];
  selectedComplaint: Complaint | null = null;
  newComment = '';
  loadingReport = false;

  constructor(private reportService: ReportService) {}

  ngOnInit(): void {
    this.loadComplaints();
  }

  loadComplaints(): void {
    // Fetch citizen complaints from API
    fetch('/api/complaints/citizen-complaints')
      .then(res => res.json())
      .then(data => (this.complaints = data));
  }

  selectComplaint(complaint: Complaint): void {
    this.selectedComplaint = complaint;
  }

  getCurrentDepartment(): string {
    if (
      !this.selectedComplaint ||
      this.selectedComplaint.currentDepartmentIndex < 0
    ) {
      return 'Completed';
    }

    const dept =
      this.selectedComplaint.departmentWorkflow[
        this.selectedComplaint.currentDepartmentIndex
      ];
    return dept.departmentName;
  }

  async addComment(): Promise<void> {
    if (!this.selectedComplaint || !this.newComment.trim()) return;

    const comment: Comment = {
      id: `comment_${Date.now()}`,
      author: 'Citizen', // Should be fetched from auth
      authorRole: 'citizen',
      text: this.newComment,
      timestamp: new Date(),
    };

    try {
      await fetch(`/api/complaints/${this.selectedComplaint.id}/comments`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(comment),
      });

      this.selectedComplaint.allComments.push(comment);
      this.newComment = '';
    } catch (error) {
      console.error('Error adding comment:', error);
    }
  }

  async downloadReport(): Promise<void> {
    if (!this.selectedComplaint) return;

    this.loadingReport = true;
    try {
      const reportBlob = await this.reportService.generatePDFReport(
        this.selectedComplaint
      );
      await this.reportService.downloadReport(
        reportBlob,
        `complaint-${this.selectedComplaint.id}`,
        'pdf'
      );
    } catch (error) {
      console.error('Error downloading report:', error);
    } finally {
      this.loadingReport = false;
    }
  }

  getStatusColor(status: string): string {
    const colors: { [key: string]: string } = {
      open: '#FFA500',
      in_progress: '#87CEEB',
      resolved: '#90EE90',
      closed: '#D3D3D3',
    };
    return colors[status] || '#CCCCCC';
  }
}
