import React from "react";
import { useNavigate } from "react-router-dom";
import { TableBlock } from "../components/runtime/TableBlock";

const Patients: React.FC = () => {
  const navigate = useNavigate();
  return (
    <div id="page-patients" style={{
                "fontFamily": "'Inter', system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif",
                "minHeight": "100vh",
                "background": "#f2f9f9",
                "color": "#1d3a3a"
              }}>
    <nav id="container_nav_2" className="assistant-nav-header" style={{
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
      <p id="text_2" style={{"fontSize": "1.25rem", "fontWeight": "700", "letterSpacing": "-0.01em", "color": "#1d3a3a"}}>{"Clinic Appointments"}</p>
      <div id="Component_2" style={{"display": "flex", "alignItems": "center", "gap": "4px"}}>
        <a id="link_5" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5b7a7a",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard" {...{"data-navigate-to": "dashboard"}}>{"Dashboard"}</a>
        <a id="link_6" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "600",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "rgba(11, 119, 209, 0.1)",
            "color": "#0B77D1",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/patients"); }} href="/patients" {...{"data-navigate-to": "patients"}}>{"Patients"}</a>
        <a id="link_7" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5b7a7a",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/doctors"); }} href="/doctors" {...{"data-navigate-to": "doctors"}}>{"Doctors"}</a>
        <a id="link_8" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5b7a7a",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/appointments"); }} href="/appointments" {...{"data-navigate-to": "appointments"}}>{"Appointments"}</a>
        <a id="link_10" style={{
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
    <main id="container_main_2" className="assistant-main" style={{"padding": "24px 16px", "margin": "0 auto", "maxWidth": "1200px"}}>
      <header id="container_header_2" className="app-head">
        <div id="container_div_19">
          <span id="span_2" className="app-eyebrow">{"People in care"}</span>
          <h1 id="h1_2">{"Patients"}</h1>
          <p id="p_3">{"Keep contact information and birth dates accurate for every patient."}</p>
        </div>
      </header>
      <section id="container_section_6" className="app-nav">
        <h2 id="h2_9" className="app-eyebrow">{"Workspace navigation"}</h2>
        <a id="a_6" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard">{"Dashboard"}</a>
        <a id="a_7" className="app-active" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/patients"); }} href="/patients">{"Patients"}</a>
        <a id="a_8" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/doctors"); }} href="/doctors">{"Doctors"}</a>
        <a id="a_9" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/appointments"); }} href="/appointments">{"Appointments"}</a>
        <a id="a_prescriptions" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/prescriptions"); }} href="/prescriptions">{"Prescriptions"}</a>
      </section>
      <section id="container_section_7" className="app-shell">
        <div id="container_div_20" className="app-panel">
          <h3 id="h3_2">{"Patient records"}</h3>
          <p id="p_4">{"Use the table controls to find, add, edit or remove a patient."}</p>
          <div id="container_div_21" className="ds-table-wrap">
            <TableBlock id="table-patient-patients" className="table-component" styles={{"width": "100%", "margin": "12px 0", "minHeight": "300px", "borderRadius": "12px"}} title="Patient directory" options={{
                "showHeader": true,
                "stripedRows": false,
                "showPagination": true,
                "rowsPerPage": 5,
                "actionButtons": true,
                "columns": [
                  {
                    "label": "Name",
                    "column_type": "field",
                    "field": "name",
                    "type": "str",
                    "required": true
                  },
                  {
                    "label": "Birth date",
                    "column_type": "field",
                    "field": "birthDate",
                    "type": "date",
                    "required": true
                  },
                  {
                    "label": "Phone",
                    "column_type": "field",
                    "field": "phone",
                    "type": "str",
                    "required": false
                  },
                  {
                    "label": "Email",
                    "column_type": "field",
                    "field": "email",
                    "type": "str",
                    "required": true
                  }
                ],
                "formColumns": [
                  {
                    "column_type": "field",
                    "field": "name",
                    "label": "name",
                    "type": "str",
                    "required": true,
                    "defaultValue": null,
                    "nullable": false
                  },
                  {
                    "column_type": "field",
                    "field": "email",
                    "label": "email",
                    "type": "str",
                    "required": true,
                    "defaultValue": null,
                    "nullable": false
                  },
                  {
                    "column_type": "field",
                    "field": "birthDate",
                    "label": "birthDate",
                    "type": "date",
                    "required": true,
                    "defaultValue": null,
                    "nullable": false
                  },
                  {
                    "column_type": "field",
                    "field": "phone",
                    "label": "phone",
                    "type": "str",
                    "required": false,
                    "defaultValue": null,
                    "nullable": true
                  },
                  {
                    "column_type": "lookup",
                    "path": "appointments",
                    "field": "appointments",
                    "lookup_field": "reason",
                    "target_field": "id",
                    "target_type": "int",
                    "entity": "Appointment",
                    "type": "list",
                    "required": false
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
              }} dataBinding={{"entity": "Patient", "endpoint": "/patient/", "row_key_fields": ["id"]}} />
          </div>
        </div>
      </section>
      <section id="container_section_8" className="app-shell">
        <h2 id="h2_10" className="app-eyebrow">{"Next step"}</h2>
        <div id="container_div_22" className="app-banner">
          <div id="container_div_23">
            <h2 id="h2_11">{"Schedule a visit"}</h2>
            <p id="p_5">{"Choose a patient and doctor when creating an appointment."}</p>
          </div>
          <a id="a_10" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/appointments"); }} href="/appointments">{"Open appointments"}</a>
        </div>
      </section>
    </main>    </div>
  );
};

export default Patients;
