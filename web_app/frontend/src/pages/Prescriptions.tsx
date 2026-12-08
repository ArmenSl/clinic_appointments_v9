import React from "react";
import { useNavigate } from "react-router-dom";
import { TableBlock } from "../components/runtime/TableBlock";

const Prescriptions: React.FC = () => {
  const navigate = useNavigate();
  return (
    <div id="page-prescriptions" style={{
                "fontFamily": "'Inter', system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif",
                "minHeight": "100vh",
                "background": "#f2f9f9",
                "color": "#1d3a3a"
              }}>
    <nav id="container_nav_5" className="assistant-nav-header" style={{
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
      <p id="text_5" style={{"fontSize": "1.25rem", "fontWeight": "700", "letterSpacing": "-0.01em", "color": "#1d3a3a"}}>{"Clinic Appointments"}</p>
      <div id="Component_5" style={{"display": "flex", "alignItems": "center", "gap": "4px"}}>
        <a id="link_21" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5b7a7a",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard" {...{"data-navigate-to": "dashboard"}}>{"Dashboard"}</a>
        <a id="link_22" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5b7a7a",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/patients"); }} href="/patients" {...{"data-navigate-to": "patients"}}>{"Patients"}</a>
        <a id="link_23" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5b7a7a",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/doctors"); }} href="/doctors" {...{"data-navigate-to": "doctors"}}>{"Doctors"}</a>
        <a id="link_24" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5b7a7a",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/appointments"); }} href="/appointments" {...{"data-navigate-to": "appointments"}}>{"Appointments"}</a>
        <a id="link_25" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "600",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "rgba(11, 119, 209, 0.1)",
            "color": "#0B77D1",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/prescriptions"); }} href="/prescriptions" {...{"data-navigate-to": "prescriptions"}}>{"Prescriptions"}</a>
      </div>
    </nav>
    <main id="container_main_5" className="assistant-main" style={{"padding": "24px 16px", "margin": "0 auto", "maxWidth": "1200px"}}>
      <section id="container_section_15" className="ds-section">
        <h1 id="h1_5" className="ds-heading">{"Prescriptions"}</h1>
        <p id="p_12">{"Review and manage prescriptions linked to appointments."}</p>
        <div id="container_div_34" className="ds-card">
          <div id="container_div_35" className="ds-table-wrap">
            <TableBlock id="table-prescription-prescriptions" className="table-component" styles={{"width": "100%", "margin": "12px 0", "minHeight": "300px", "borderRadius": "12px"}} title="Prescription register" options={{
                "showHeader": true,
                "stripedRows": false,
                "showPagination": true,
                "rowsPerPage": 5,
                "actionButtons": true,
                "emptyText": "No prescriptions yet. Add one and link it to an appointment.",
                "columns": [
                  {
                    "label": "Medication",
                    "column_type": "field",
                    "field": "medication",
                    "type": "str",
                    "required": true
                  },
                  {
                    "label": "Dosage",
                    "column_type": "field",
                    "field": "dosage",
                    "type": "str",
                    "required": true
                  },
                  {
                    "label": "Instructions",
                    "column_type": "field",
                    "field": "instructions",
                    "type": "str",
                    "required": true
                  },
                  {
                    "label": "Appointment",
                    "column_type": "lookup",
                    "path": "appointment",
                    "field": "appointment",
                    "lookup_field": "reason",
                    "target_field": "id",
                    "target_type": "int",
                    "entity": "Appointment",
                    "type": "str",
                    "required": true
                  }
                ],
                "formColumns": [
                  {
                    "column_type": "field",
                    "field": "medication",
                    "label": "medication",
                    "type": "str",
                    "required": true,
                    "defaultValue": null,
                    "nullable": false
                  },
                  {
                    "column_type": "field",
                    "field": "dosage",
                    "label": "dosage",
                    "type": "str",
                    "required": true,
                    "defaultValue": null,
                    "nullable": false
                  },
                  {
                    "column_type": "field",
                    "field": "instructions",
                    "label": "instructions",
                    "type": "str",
                    "required": true,
                    "defaultValue": null,
                    "nullable": false
                  },
                  {
                    "column_type": "lookup",
                    "path": "appointment",
                    "field": "appointment",
                    "lookup_field": "reason",
                    "target_field": "id",
                    "target_type": "int",
                    "entity": "Appointment",
                    "type": "str",
                    "required": true
                  }
                ]
              }} dataBinding={{"entity": "Prescription", "endpoint": "/prescription/", "row_key_fields": ["id"]}} />
          </div>
        </div>
      </section>
    </main>    </div>
  );
};

export default Prescriptions;
