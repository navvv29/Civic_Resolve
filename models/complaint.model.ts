export interface DepartmentTask {
  departmentId: string;
  departmentName: string;
  status: 'pending' | 'in_progress' | 'completed' | 'rejected';
  assignedTo: string;
  comments: Comment[];
  startDate?: Date;
  completionDate?: Date;
  priority: number; // order in workflow
}

export interface Comment {
  id: string;
  author: string;
  authorRole: 'admin' | 'citizen';
  text: string;
  timestamp: Date;
  attachments?: string[];
}

export interface ImageAnalysis {
  severity: 'low' | 'medium' | 'high' | 'critical';
  confidence: number;
  description: string;
  suggestedDepartments: string[];
}

export interface Complaint {
  id: string;
  citizenId: string;
  title: string;
  description: string;
  category: string;
  location: string;
  createdDate: Date;
  status: 'open' | 'in_progress' | 'resolved' | 'closed';
  priority: 'low' | 'medium' | 'high' | 'critical';
  language: string;
  
  // Multi-department workflow
  departmentWorkflow: DepartmentTask[];
  currentDepartmentIndex: number;
  
  // AI Image Analysis
  attachedImages?: string[];
  imageAnalysis?: ImageAnalysis;
  
  // Comments from all stakeholders
  allComments: Comment[];
  
  // Report tracking
  reportGenerated: boolean;
  reportPath?: string;
}

export interface WorkflowChart {
  complaintId: string;
  departments: DepartmentTask[];
  flowDiagram: string; // SVG or JSON representation
}
