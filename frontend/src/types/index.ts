export type LanguageCode = "en" | "ta" | "hi";
export type GuidanceMode = "simple" | "detailed" | "visual" | "voice";
export type VoiceState = "idle" | "listening" | "processing" | "speaking" | "error";

export interface User {
  id: string;
  full_name: string;
  email: string;
  phone?: string | null;
  role: string;
  is_admin: boolean;
  preferred_language: LanguageCode;
  saved_services: string[];
  recently_viewed: string[];
  onboarding_completed: boolean;
  created_at?: string;
}

export interface AccessibilitySettings {
  language: LanguageCode;
  interaction_mode: "voice" | "text" | "both";
  text_scale: number;
  high_contrast: boolean;
  reduced_motion: boolean;
  voice_enabled: boolean;
  speech_rate: number;
  simplified_ui: boolean;
  guidance_mode: GuidanceMode;
  captions_enabled: boolean;
  screen_reader_hints: boolean;
}

export interface ServiceCategory {
  id: string;
  label: Record<string, string>;
  description: Record<string, string>;
  icon: string;
}

export interface SourceReference {
  title: string;
  url?: string;
  last_verified_date?: string;
  verification_status?: string;
  excerpt?: string;
}

export interface PublicService {
  id: string;
  slug: string;
  category: string;
  title: Record<string, string>;
  description: Record<string, string>;
  who_can_apply: Record<string, string[]>;
  eligibility_criteria: Array<{
    id: string;
    type: string;
    expected: unknown;
    label: Record<string, string>;
    explanation: Record<string, string>;
  }>;
  required_documents: Array<{
    id: string;
    name: Record<string, string>;
    required: boolean;
  }>;
  application_steps: Array<{
    step: number;
    title: Record<string, string>;
    detail: Record<string, string>;
  }>;
  fees_verified?: string;
  processing_time_verified?: string;
  official_website?: string;
  source_references: SourceReference[];
  verification_status: "verified_reference" | "sample_demo" | "unverified";
  last_verified_date?: string;
  is_popular: boolean;
}

export interface FormField {
  name: string;
  type: "text" | "textarea" | "number" | "date" | "phone" | "select";
  required: boolean;
  step: number;
  options?: string[];
  option_labels?: Record<string, Record<string, string>>;
  label: Record<string, string>;
  help: Record<string, string>;
  example?: string;
}

export interface FormSection {
  id: number;
  title: Record<string, string>;
}

export interface FormDocItem {
  id: string;
  label: Record<string, string>;
  required: boolean;
}

export interface FormTemplate {
  id: string;
  form_code?: string;
  service_id: string;
  service_slug: string;
  department?: Record<string, string>;
  official_portal_url?: string;
  title: Record<string, string>;
  disclaimer: Record<string, string>;
  sections?: FormSection[];
  fields: FormField[];
  document_checklist?: FormDocItem[];
  practice_sample_values?: Record<string, string | number>;
}

export interface FormDraft {
  id: string;
  service_id: string;
  template_id: string;
  values: Record<string, string | number>;
  language: LanguageCode;
  is_practice_mode: boolean;
  current_step: number;
  status: "draft" | "reviewed" | "prepared";
  user_confirmed_review: boolean;
  completion_percentage: number;
  created_at: string;
  updated_at: string;
}

export interface AssistantResponse {
  conversation_id: string;
  reply: string;
  intent: {
    intent: string;
    service_slug?: string | null;
    language: LanguageCode;
    detected_input_style: string;
    action: string;
    confidence: number;
  };
  citations: SourceReference[];
  suggested_actions: Array<{ label: string; route: string }>;
  needs_confirmation: boolean;
  verified: boolean;
  llm_used: boolean;
}

export interface DocumentRecord {
  id: string;
  original_filename: string;
  file_ext: string;
  size_bytes: number;
  extracted_text: string;
  ocr_engine: string;
  ocr_confidence: string;
  uncertain_sections: string[];
  needs_manual_entry: boolean;
  extraction_message: string;
  analysis: {
    detected_language: string;
    important_dates: string[];
    amounts: string[];
    identified_requirements: string[];
    rejection_indicators: string[];
    line_count: number;
    char_count: number;
  };
  uploaded_at: string;
}

export interface ApplicationRecord {
  id: string;
  service_id: string;
  service_slug: string;
  draft_id?: string | null;
  title: string;
  status: string;
  official_submission_status: string;
  official_reference_number: string | null;
  official_website?: string;
  form_values: Record<string, unknown>;
  notes?: string;
  is_practice_mode: boolean;
  timeline: Array<{ timestamp: string; event: string; detail: string }>;
  created_at: string;
}

export interface NotificationItem {
  id: string;
  title: string;
  message: string;
  category: string;
  is_read: boolean;
  created_at: string;
}

export interface SupportRequestItem {
  id: string;
  subject: string;
  description: string;
  preferred_language: LanguageCode;
  contact_preference: string;
  status: string;
  note?: string;
  share_consent_given: boolean;
  created_at: string;
}
