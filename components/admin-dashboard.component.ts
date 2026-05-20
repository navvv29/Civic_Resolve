import { Component, OnInit } from '@angular/core';
import { Complaint, DepartmentTask } from '../models/complaint.model';
import { WorkflowService } from '../services/workflow.service';
import { ReportService } from '../services/report.service';

@Component({
  selector: 'app-admin-dashboard',
  templateUrl: './admin-dashboard.component.html',
  styleUrls: ['./admin-dashboard.component.css'],
})
export class AdminDashboardComponent implements OnInit {
  complaints: Complaint[] = [];
  selectedComplaint: Complaint | null = null;
  adminComment = '';
  loadingReport = false;

  constructor(
    private workflowService: WorkflowService,
    private reportService: ReportService
  ) {}

  ngOnInit(): void {
    this.loadComplaints();
  }

  loadComplaints(): void {
    fetch('/api/complaints/all').then(res =>
      res.json().then(data => (this.complaints = data))
    );
  }

  selectComplaint(complaint: Complaint): void {
    this.selectedComplaint = complaint;
  }

  async markDepartmentSolved(): Promise<void> {
    if (!this.selectedComplaint) return;

    try {
      const updatedComplaint = await this.workflowService.markDepartmentSolved(
        this.selectedComplaint.id,
        this.selectedComplaint.currentDepartmentIndex
      );

      if (updatedComplaint.status === 'resolved') {
        alert('Complaint resolved!');
      } else {
        // Route to next department
        await this.workflowService.routeToNextDepartment(updatedComplaint);
        this.selectedComplaint = updatedComplaint;
        alert('Complaint forwarded to next department');
      }
    } catch (error) {
      console.error('Error marking department solved:', error);
    }
  }

  async addAdminComment(): Promise<void> {
    if (!this.selectedComplaint || !this.adminComment.trim()) return;

    const comment = {
      id: `comment_${Date.now()}`,
      author: 'Administrator',
      authorRole: 'admin',
      text: this.adminComment,
      timestamp: new Date(),
    };

    try {
      await fetch(
        `/api/complaints/${this.selectedComplaint.id}/comments`,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(comment),
        }
      );

      this.selectedComplaint.allComments.push(comment);
      this.adminComment = '';
    } catch (error) {
      console.error('Error adding comment:', error);
    }
  }

  viewFlowChart(): void {
    if (!this.selectedComplaint) return;
    const flowChart = this.workflowService.generateFlowChart(
      this.selectedComplaint
    );
    console.log('Flow Chart:', flowChart);
    // Display flowChart.flowDiagram as SVG in modal
  }

  async downloadComplaintReport(): Promise<void> {
    if (!this.selectedComplaint) return;

    this.loadingReport = true;
    try {
      const reportBlob = await this.reportService.generatePDFReport(
        this.selectedComplaint
      );
      await this.reportService.downloadReport(
        reportBlob,
        `complaint-report-${this.selectedComplaint.id}`,
        'pdf'
      );
    } catch (error) {
      console.error('Error downloading report:', error);
    } finally {
      this.loadingReport = false;
    }
  }

  assignDepartment(departmentId: string, adminId: string): void {
    if (!this.selectedComplaint) return;

    this.workflowService
      .assignDepartment(this.selectedComplaint.id, departmentId, adminId)
      .catch(error => console.error('Assignment error:', error));
  }
}
