import React from "react";
import { useNavigate } from "react-router-dom";
import { TableBlock } from "../components/runtime/TableBlock";

const Appointments: React.FC = () => {
  const navigate = useNavigate();
  return (
    <div id="page-appointments" style={{
              "fontFamily": "'Inter', system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif",
              "minHeight": "100vh",
              "background": "#f2f9f9",
              "color": "#1d3a3a"
            }}>
    <nav id="container_nav_4" className="assistant-nav-header" style={{
        "padding": "0 32px",
        "fontFamily": "'Inter', system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif",
        "position": "sticky",
        "top": "0",
        "zIndex": 50,
        "display": "flex",
        "background": "#ffffff",
        "borderBottom": "1px solid #d3e6e5",
        "boxShadow": "0 1px 3px rgba(0,0,0,0.06)",
        "justifyContent": "space-between",
        "alignItems": "center",
        "minHeight": "64px"
      }}>
      <p id="text_4" style={{"fontSize": "1.25rem", "fontWeight": "700", "letterSpacing": "-0.01em", "color": "#1d3a3a"}}>{"Clinic Appointments"}</p>
      <div id="Component_4" style={{"display": "flex", "alignItems": "center", "gap": "4px"}}>
        <a id="link_13" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5b7a7a",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard" {...{"data-navigate-to": "dashboard"}}>{"Dashboard"}</a>
        <a id="link_14" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5b7a7a",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/patients"); }} href="/patients" {...{"data-navigate-to": "patients"}}>{"Patients"}</a>
        <a id="link_15" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5b7a7a",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/doctors"); }} href="/doctors" {...{"data-navigate-to": "doctors"}}>{"Doctors"}</a>
        <a id="link_16" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "600",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "rgba(11, 119, 209, 0.1)",
            "color": "#0B77D1",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/appointments"); }} href="/appointments" {...{"data-navigate-to": "appointments"}}>{"Appointments"}</a>
        <a id="link_20" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5b7a7a",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/prescriptions"); }} href="/prescriptions" {...{"data-navigate-to": "prescriptions"}}>{"Prescriptions"}</a>
      </div>
    </nav>
    <main id="container_main_4" className="assistant-main" style={{"padding": "24px 16px", "margin": "0 auto", "maxWidth": "1200px"}}>
      <header id="container_header_4" className="app-head">
        <div id="container_div_29">
          <span id="span_4" className="app-eyebrow">{"Visit operations"}</span>
          <h1 id="h1_4">{"Appointments"}</h1>
          <p id="p_9">{"Manage scheduled, completed and cancelled visits alongside their patients and doctors."}</p>
        </div>
      </header>
      <section id="container_section_12" className="app-nav">
        <h2 id="h2_16" className="app-eyebrow">{"Workspace navigation"}</h2>
        <a id="a_16" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard">{"Dashboard"}</a>
        <a id="a_17" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/patients"); }} href="/patients">{"Patients"}</a>
        <a id="a_18" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/doctors"); }} href="/doctors">{"Doctors"}</a>
        <a id="a_19" className="app-active" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/appointments"); }} href="/appointments">{"Appointments"}</a>
        <a id="a_20" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/prescriptions"); }} href="/prescriptions">{"Prescriptions"}</a>
      </section>
      <section id="container_section_13" className="app-shell">
        <h2 id="h2_17" className="app-eyebrow">{"Scheduling guidance"}</h2>
        <div id="container_div_30" className="app-banner">
          <div id="container_div_31">
            <h2 id="h2_18">{"Check the doctor’s availability"}</h2>
            <p id="p_10">{"Review existing visit times before adding or changing an appointment. Available statuses are SCHEDULED, DONE and CANCELLED."}</p>
          </div>
        </div>
      </section>
      <section id="container_section_14" className="app-shell">
        <div id="container_div_32" className="app-panel">
          <h3 id="h3_4">{"Visit records"}</h3>
          <p id="p_11">{"Use the table controls to sort, find, add or edit visits. Keep cancelled visits in the register by changing their status rather than deleting them."}</p>
          <div id="container_div_33" className="ds-table-wrap">
            <TableBlock id="table-appointment-appointments" className="table-component" styles={{"width": "100%", "margin": "12px 0", "minHeight": "300px", "borderRadius": "12px"}} title="Appointment register" options={{
                "showHeader": true,
                "stripedRows": false,
                "showPagination": true,
                "rowsPerPage": 5,
                "actionButtons": true,
                "columns": [
                  {
                    "label": "Start time",
                    "column_type": "field",
                    "field": "startTime",
                    "type": "datetime",
                    "required": true
                  },
                  {
                    "label": "Duration minutes",
                    "column_type": "field",
                    "field": "durationMinutes",
                    "type": "int",
                    "required": true
                  },
                  {
                    "label": "Reason",
                    "column_type": "field",
                    "field": "reason",
                    "type": "str",
                    "required": true
                  },
                  {
                    "label": "Status",
                    "column_type": "field",
                    "field": "status",
                    "type": "enum",
                    "options": [
                      "SCHEDULED",
                      "DONE",
                      "CANCELLED"
                    ],
                    "required": true
                  },
                  {
                    "label": "Patient",
                    "column_type": "lookup",
                    "path": "patient",
                    "field": "patient",
                    "lookup_field": "name",
                    "target_field": "id",
                    "target_type": "int",
                    "entity": "Patient",
                    "type": "str",
                    "required": true
                  },
                  {
                    "label": "Doctor",
                    "column_type": "lookup",
                    "path": "doctor",
                    "field": "doctor",
                    "lookup_field": "name",
                    "target_field": "id",
                    "target_type": "int",
                    "entity": "Doctor",
                    "type": "str",
                    "required": true
                  },
                  {
                    "label": "Prescriptions",
                    "column_type": "lookup",
                    "path": "prescription",
                    "field": "prescription",
                    "lookup_field": "medication",
                    "target_field": "id",
                    "target_type": "int",
                    "entity": "Prescription",
                    "type": "list",
                    "required": false
                  }
                ],
                "formColumns": [
                  {
                    "column_type": "field",
                    "field": "startTime",
                    "label": "startTime",
                    "type": "datetime",
                    "required": true,
                    "defaultValue": null,
                    "nullable": false
                  },
                  {
                    "column_type": "field",
                    "field": "durationMinutes",
                    "label": "durationMinutes",
                    "type": "int",
                    "required": true,
                    "defaultValue": null,
                    "nullable": false
                  },
                  {
                    "column_type": "field",
                    "field": "reason",
                    "label": "reason",
                    "type": "str",
                    "required": true,
                    "defaultValue": null,
                    "nullable": false
                  },
                  {
                    "column_type": "field",
                    "field": "status",
                    "label": "status",
                    "type": "enum",
                    "required": true,
                    "defaultValue": null,
                    "options": [
                      "SCHEDULED",
                      "DONE",
                      "CANCELLED"
                    ],
                    "nullable": false
                  },
                  {
                    "column_type": "lookup",
                    "path": "patient",
                    "field": "patient",
                    "lookup_field": "name",
                    "target_field": "id",
                    "target_type": "int",
                    "entity": "Patient",
                    "type": "str",
                    "required": true
                  },
                  {
                    "column_type": "lookup",
                    "path": "doctor",
                    "field": "doctor",
                    "lookup_field": "name",
                    "target_field": "id",
                    "target_type": "int",
                    "entity": "Doctor",
                    "type": "str",
                    "required": true
                  },
                  {
                    "column_type": "lookup",
                    "path": "managedByStaff",
                    "field": "managedByStaff",
                    "lookup_field": "email",
                    "target_field": "id",
                    "target_type": "int",
                    "entity": "Staff",
                    "type": "list",
                    "required": false
                  }
                ]
              }} dataBinding={{"entity": "Appointment", "endpoint": "/appointment/", "row_key_fields": ["id"]}} />
          </div>
        </div>
      </section>
    </main>    </div>
  );
};

export default Appointments;
