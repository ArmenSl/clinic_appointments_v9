import React from "react";
import { useNavigate } from "react-router-dom";
import { TableBlock } from "../components/runtime/TableBlock";

const Doctors: React.FC = () => {
  const navigate = useNavigate();
  return (
    <div id="page-doctors" style={{
              "fontFamily": "'Inter', system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif",
              "minHeight": "100vh",
              "background": "#f2f9f9",
              "color": "#1d3a3a"
            }}>
    <nav id="container_nav_3" className="assistant-nav-header" style={{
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
      <p id="text_3" style={{"fontSize": "1.25rem", "fontWeight": "700", "letterSpacing": "-0.01em", "color": "#1d3a3a"}}>{"Clinic Appointments"}</p>
      <div id="Component_3" style={{"display": "flex", "alignItems": "center", "gap": "4px"}}>
        <a id="link_9" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5b7a7a",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard" {...{"data-navigate-to": "dashboard"}}>{"Dashboard"}</a>
        <a id="link_10" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5b7a7a",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/patients"); }} href="/patients" {...{"data-navigate-to": "patients"}}>{"Patients"}</a>
        <a id="link_11" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "600",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "rgba(11, 119, 209, 0.1)",
            "color": "#0B77D1",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/doctors"); }} href="/doctors" {...{"data-navigate-to": "doctors"}}>{"Doctors"}</a>
        <a id="link_12" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5b7a7a",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/appointments"); }} href="/appointments" {...{"data-navigate-to": "appointments"}}>{"Appointments"}</a>
        <a id="link_15" style={{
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
    <main id="container_main_3" className="assistant-main" style={{"padding": "24px 16px", "margin": "0 auto", "maxWidth": "1200px"}}>
      <header id="container_header_3" className="app-head">
        <div id="container_div_24">
          <span id="span_3" className="app-eyebrow">{"Care team"}</span>
          <h1 id="h1_3">{"Doctors"}</h1>
          <p id="p_6">{"Manage each clinician's name and specialty."}</p>
        </div>
      </header>
      <section id="container_section_9" className="app-nav">
        <h2 id="h2_12" className="app-eyebrow">{"Workspace navigation"}</h2>
        <a id="a_11" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard">{"Dashboard"}</a>
        <a id="a_12" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/patients"); }} href="/patients">{"Patients"}</a>
        <a id="a_13" className="app-active" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/doctors"); }} href="/doctors">{"Doctors"}</a>
        <a id="a_14" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/appointments"); }} href="/appointments">{"Appointments"}</a>
        <a id="a_21" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/prescriptions"); }} href="/prescriptions">{"Prescriptions"}</a>
      </section>
      <section id="container_section_10" className="app-shell">
        <h2 id="h2_13" className="app-eyebrow">{"Clinician directory"}</h2>
        <div id="container_div_25" className="app-panel">
          <h3 id="h3_3">{"Doctor records"}</h3>
          <p id="p_7">{"Use the table controls to find, add, edit or remove a doctor."}</p>
          <div id="container_div_26" className="ds-table-wrap">
            <TableBlock id="table-doctor-doctors" className="table-component" styles={{"width": "100%", "margin": "12px 0", "minHeight": "300px", "borderRadius": "12px"}} title="Doctor directory" options={{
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
                    "label": "Specialty",
                    "column_type": "field",
                    "field": "specialty",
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
                    "field": "specialty",
                    "label": "specialty",
                    "type": "str",
                    "required": true,
                    "defaultValue": null,
                    "nullable": false
                  },
                  {
                    "column_type": "lookup",
                    "path": "appointments_1",
                    "field": "appointments_1",
                    "lookup_field": "reason",
                    "target_field": "id",
                    "target_type": "int",
                    "entity": "Appointment",
                    "type": "list",
                    "required": false
                  },
                  {
                    "column_type": "lookup",
                    "path": "managedByStaff_1",
                    "field": "managedByStaff_1",
                    "lookup_field": "email",
                    "target_field": "id",
                    "target_type": "int",
                    "entity": "Staff",
                    "type": "list",
                    "required": false
                  }
                ]
              }} dataBinding={{"entity": "Doctor", "endpoint": "/doctor/", "row_key_fields": ["id"]}} />
          </div>
        </div>
      </section>
      <section id="container_section_11" className="app-shell">
        <h2 id="h2_14" className="app-eyebrow">{"Scheduling"}</h2>
        <div id="container_div_27" className="app-banner">
          <div id="container_div_28">
            <h2 id="h2_15">{"Review the appointment roster"}</h2>
            <p id="p_8">{"See which doctor is linked to each visit in the appointments table."}</p>
          </div>
          <a id="a_15" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/appointments"); }} href="/appointments">{"View appointments"}</a>
        </div>
      </section>
    </main>    </div>
  );
};

export default Doctors;
