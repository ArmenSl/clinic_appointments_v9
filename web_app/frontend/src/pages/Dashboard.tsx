import React from "react";
import { useNavigate } from "react-router-dom";
import { ChartBlock } from "../components/runtime/ChartBlock";
import { TableBlock } from "../components/runtime/TableBlock";
import { MetricCardBlock } from "../components/runtime/MetricCardBlock";

const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  return (
    <div id="page-dashboard" style={{
    "fontFamily": "'Inter', system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif",
    "minHeight": "100vh",
    "background": "#f2f9f9",
    "color": "#1d3a3a"
  }}>
    <nav id="container_nav" className="assistant-nav-header" style={{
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
      <p id="text" style={{"fontSize": "1.25rem", "fontWeight": "700", "letterSpacing": "-0.01em", "color": "#1d3a3a"}}>{"Clinic Appointments"}</p>
      <div id="Component" style={{"display": "flex", "alignItems": "center", "gap": "4px"}}>
        <a id="link" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "600",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "rgba(11, 119, 209, 0.1)",
            "color": "#0B77D1",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard" {...{"data-navigate-to": "dashboard"}}>{"Dashboard"}</a>
        <a id="link_2" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5b7a7a",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/patients"); }} href="/patients" {...{"data-navigate-to": "patients"}}>{"Patients"}</a>
        <a id="link_3" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5b7a7a",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/doctors"); }} href="/doctors" {...{"data-navigate-to": "doctors"}}>{"Doctors"}</a>
        <a id="link_4" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5b7a7a",
            "borderRadius": "14px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/appointments"); }} href="/appointments" {...{"data-navigate-to": "appointments"}}>{"Appointments"}</a>
        <a id="link_5" style={{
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
    <main id="container_main" className="assistant-main" style={{"padding": "24px 16px", "margin": "0 auto", "maxWidth": "1200px"}}>
      <header id="container_header" className="app-head">
        <div id="container_div">
          <span id="span" className="app-eyebrow">{"Clinic workspace"}</span>
          <h1 id="h1">{"Dashboard"}</h1>
          <p id="p">{"See your patient roster, care team and appointment activity in one place."}</p>
        </div>
        <div id="container_div_2" className="app-actions">
          <a id="a" className="ds-btn ds-btn-primary" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/appointments"); }} href="/appointments">{"Manage appointments"}</a>
        </div>
      </header>
      <section id="container_section" className="app-nav">
        <h2 id="h2" className="app-eyebrow">{"Workspace navigation"}</h2>
        <a id="a_2" className="app-active" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard">{"Dashboard"}</a>
        <a id="a_3" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/patients"); }} href="/patients">{"Patients"}</a>
        <a id="a_4" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/doctors"); }} href="/doctors">{"Doctors"}</a>
        <a id="a_5" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/appointments"); }} href="/appointments">{"Appointments"}</a>
        <a id="a_prescriptions" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/prescriptions"); }} href="/prescriptions">{"Prescriptions"}</a>
      </section>
      <section id="container_section_2" className="ds-section">
        <div id="container_div_3" className="ds-grid-3">
          <div id="container_div_4" className="app-shell">
            <h2 id="h2_2" className="app-eyebrow">{"At a glance"}</h2>
            <div id="container_div_5" className="app-grid">
              <div id="container_div_6" className="app-panel">
                <MetricCardBlock id="metric_card" className="metric-card-component" styles={{"width": "100%", "margin": "8px 0", "minHeight": "140px"}} metric={{
                    "metricTitle": "Total patients",
                    "format": "number",
                    "valueColor": "#2c3e50",
                    "valueSize": 32,
                    "showTrend": false,
                    "positiveColor": "#27ae60",
                    "negativeColor": "#e74c3c",
                    "value": 0
                  }} dataBinding={{"entity": "Patient", "endpoint": "/patient/", "row_key_fields": ["id"], "aggregation": "count"}} />
              </div>
            </div>
          </div>
          <div id="container_div_7" className="app-shell">
            <h2 id="h2_3" className="app-eyebrow">{"Care team"}</h2>
            <div id="container_div_8" className="app-panel">
              <MetricCardBlock id="metric_card_2" className="metric-card-component" styles={{"width": "100%", "margin": "8px 0", "minHeight": "140px"}} metric={{
                  "metricTitle": "Total doctors",
                  "format": "number",
                  "valueColor": "#2c3e50",
                  "valueSize": 32,
                  "showTrend": false,
                  "positiveColor": "#27ae60",
                  "negativeColor": "#e74c3c",
                  "value": 0
                }} dataBinding={{"entity": "Doctor", "endpoint": "/doctor/", "row_key_fields": ["id"], "aggregation": "count"}} />
            </div>
          </div>
          <div id="container_div_9" className="app-shell">
            <h2 id="h2_4" className="app-eyebrow">{"Scheduled care"}</h2>
            <div id="container_div_10" className="app-panel">
              <MetricCardBlock id="metric_card_3" className="metric-card-component" styles={{"width": "100%", "margin": "8px 0", "minHeight": "140px"}} metric={{
                  "metricTitle": "Scheduled appointments",
                  "format": "number",
                  "valueColor": "#2c3e50",
                  "valueSize": 32,
                  "showTrend": false,
                  "positiveColor": "#27ae60",
                  "negativeColor": "#e74c3c",
                  "value": 0
                }} dataBinding={{"entity": "Appointment", "endpoint": "/appointment/", "row_key_fields": ["id"], "filter_expression": "status == SCHEDULED", "aggregation": "count"}} />
            </div>
          </div>
          <div id="container_div_11" className="app-shell">
            <h2 id="h2_5" className="app-eyebrow">{"Visit length"}</h2>
            <div id="container_div_12" className="app-panel">
              <MetricCardBlock id="metric_card_4" className="metric-card-component" styles={{"width": "100%", "margin": "8px 0", "minHeight": "140px"}} metric={{
                  "metricTitle": "Average appointment duration in minutes",
                  "format": "number",
                  "valueColor": "#2c3e50",
                  "valueSize": 32,
                  "showTrend": false,
                  "positiveColor": "#27ae60",
                  "negativeColor": "#e74c3c",
                  "value": 0
                }} dataBinding={{"entity": "Appointment", "endpoint": "/appointment/", "row_key_fields": ["id"], "data_field": "durationMinutes", "aggregation": "average"}} />
            </div>
          </div>
        </div>
      </section>
      <section id="container_section_3" className="app-shell">
        <h2 id="h2_6" className="app-eyebrow">{"Appointment activity"}</h2>
        <div id="container_div_13" className="app-panel">
          <div id="container_div_14">
            <ChartBlock id="Appointments_by_status" className="pie-chart-component" styles={{"width": "100%", "margin": "12px 0", "minHeight": "400px", "borderRadius": "12px"}} chartType="pie-chart" title="Appointments by status" color="default" chart={{
                "showLegend": true,
                "legendPosition": "bottom",
                "showLabels": true,
                "labelPosition": "inside",
                "paddingAngle": 0,
                "innerRadius": 0,
                "outerRadius": 80,
                "startAngle": 0,
                "endAngle": 360
              }} series={[
                {
                  "name": "Appointment",
                  "label": "Appointment",
                  "color": "#00C49F",
                  "dataSource": "appointment",
                  "endpoint": "/appointment/",
                  "labelField": "status",
                  "aggregation": "count"
                }
              ]} dataBinding={{"entity": "Appointment", "endpoint": "/appointment/", "row_key_fields": ["id"], "label_field": "status", "aggregation": "count"}} />
          </div>
        </div>
      </section>
      <section id="container_section_4" className="app-shell">
        <h2 id="h2_7" className="app-eyebrow">{"Care team workload"}</h2>
        <div id="container_div_15" className="app-panel">
          <div id="container_div_16">
            <ChartBlock id="Average_appointment_duration_by_doctor" className="bar-chart-component" styles={{"width": "100%", "margin": "12px 0", "minHeight": "400px", "borderRadius": "12px"}} chartType="bar-chart" title="Average appointment duration by doctor" color="#3498db" chart={{
                "barWidth": 30,
                "orientation": "vertical",
                "showGrid": true,
                "showLegend": true,
                "showTooltip": true,
                "stacked": false,
                "animate": true,
                "legendPosition": "top",
                "gridColor": "#e0e0e0",
                "barGap": 4
              }} series={[
                {
                  "name": "Duration_minutes",
                  "label": "Duration minutes",
                  "color": "#3498db",
                  "dataSource": "appointment",
                  "endpoint": "/appointment/",
                  "labelField": "reason",
                  "dataField": "durationMinutes",
                  "aggregation": "average"
                }
              ]} />
          </div>
        </div>
      </section>
      <section id="container_section_5" className="app-shell">
        <h2 id="h2_8" className="app-eyebrow">{"Visit records"}</h2>
        <div id="container_div_17" className="app-panel">
          <h3 id="h3">{"Appointments"}</h3>
          <p id="p_2">{"Review visit details here, or open the appointments screen to manage records."}</p>
          <div id="container_div_18" className="ds-table-wrap">
            <TableBlock id="table-appointment-dashboard" className="table-component" styles={{"width": "100%", "margin": "12px 0", "minHeight": "300px", "borderRadius": "12px"}} title="Appointment overview" options={{
                "showHeader": true,
                "stripedRows": false,
                "showPagination": true,
                "rowsPerPage": 5,
                "actionButtons": false,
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
                    "lookup_field": "email",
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
                    "lookup_field": "email",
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

export default Dashboard;
