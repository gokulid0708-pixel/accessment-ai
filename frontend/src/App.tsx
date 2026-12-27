import React from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import { Layout } from "./components/Layout";
import { WelcomePage } from "./pages/WelcomePage";
import { OnboardingPage } from "./pages/OnboardingPage";
import { AdminLoginPage, ForgotPasswordPage, LoginPage, RegisterPage } from "./pages/AuthPages";
import { DashboardPage } from "./pages/DashboardPage";
import { AssistantPage } from "./pages/AssistantPage";
import { ServiceDetailPage, ServicesPage } from "./pages/ServicesPage";
import { EligibilityPage } from "./pages/EligibilityPage";
import { SmartFormPage } from "./pages/SmartFormPage";
import { DocumentsPage } from "./pages/DocumentsPage";
import {
  ApplicationDetailPage,
  ApplicationsPage,
  NotificationsPage,
  SavedServicesPage,
} from "./pages/ApplicationsPage";
import {
  AccessibilitySettingsPage,
  HelpCentrePage,
  ProfilePage,
  SupportRequestPage,
} from "./pages/SettingsAndSupportPages";
import { AdminDashboardPage } from "./pages/AdminPages";

export const App: React.FC = () => {
  return (
    <Routes>
      {/* Standalone entry, onboarding & auth screens */}
      <Route path="/" element={<WelcomePage />} />
      <Route path="/onboarding" element={<OnboardingPage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/forgot-password" element={<ForgotPasswordPage />} />
      <Route path="/admin/login" element={<AdminLoginPage />} />

      {/* Main application shell */}
      <Route element={<Layout />}>
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/assistant" element={<AssistantPage />} />
        <Route path="/services" element={<ServicesPage />} />
        <Route path="/services/:id" element={<ServiceDetailPage />} />
        <Route path="/eligibility" element={<EligibilityPage />} />
        <Route path="/forms/wizard" element={<SmartFormPage />} />
        <Route path="/documents/upload" element={<DocumentsPage />} />
        <Route path="/documents/scanner" element={<DocumentsPage />} />
        <Route path="/documents/explain" element={<DocumentsPage />} />
        <Route path="/applications" element={<ApplicationsPage />} />
        <Route path="/applications/:id" element={<ApplicationDetailPage />} />
        <Route path="/saved-services" element={<SavedServicesPage />} />
        <Route path="/notifications" element={<NotificationsPage />} />
        <Route path="/settings/accessibility" element={<AccessibilitySettingsPage />} />
        <Route path="/settings/language" element={<AccessibilitySettingsPage />} />
        <Route path="/profile" element={<ProfilePage />} />
        <Route path="/support" element={<HelpCentrePage />} />
        <Route path="/support/request" element={<SupportRequestPage />} />
        <Route path="/admin" element={<AdminDashboardPage />} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
};

export default App;
