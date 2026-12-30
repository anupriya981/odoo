/** @odoo-module **/
import { registry } from "@web/core/registry";
import { Component, onWillStart, onMounted, onPatched, onWillUnmount, useState, useRef } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { loadJS } from "@web/core/assets";

export class EduFacultyDashboard extends Component {
    static template = "education_dashboard.FacultyDashboard";
    static props = ["*"];

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.state = useState({
            loading: true,
            data: {},
            expandedId: null,
            attendanceDates: {},
            // Per-faculty date range for the Attendance Overview chart
            attendanceRanges: {},
            // Global filters (sent to the server)
            filters: { date_from: "", date_to: "", class_id: "" },
        });
        this._loadSeq = 0;
        this.classFilterRef = useRef("classFilter");
        this.chartInstances = new Map();

        onWillStart(async () => {
            await loadJS("/web/static/lib/Chart/Chart.js");
            await this.load();
        });

        onMounted(() => {
            this._syncClassFilter();
            this._renderAllCharts();
        });
        onPatched(() => {
            this._syncClassFilter();
            this._renderAllCharts();
        });

        onWillUnmount(() => {
            this._destroyCharts();
        });
    }

    _destroyCharts() {
        for (const chart of this.chartInstances.values()) {
            chart.destroy();
        }
        this.chartInstances.clear();
    }

    /**
     * @param {{silent?: boolean}} options silent = keep the dashboard on screen
     *        (no loading spinner) so the filter inputs aren't destroyed while
     *        the user is interacting with them.
     */
    async load({ silent = false } = {}) {
        const seq = ++this._loadSeq;
        if (!silent) {
            this.state.loading = true;
        }
        try {
            const data = await this.orm.call(
                "education.dashboard",
                "get_faculty_dashboard",
                [false],
                {
                    filters: {
                        date_from: this.state.filters.date_from || false,
                        date_to: this.state.filters.date_to || false,
                        class_id: this.state.filters.class_id
                            ? parseInt(this.state.filters.class_id, 10)
                            : false,
                    },
                }
            );
            // Ignore stale responses if filters changed again while waiting
            if (seq === this._loadSeq) {
                this.state.data = data;
            }
        } finally {
            if (seq === this._loadSeq) {
                this.state.loading = false;
            }
        }
    }


    /** Keep the class <select> showing the current filter after every render. */
    _syncClassFilter() {
        const el = this.classFilterRef.el;
        if (el) {
            const value = String(this.state.filters.class_id || "");
            if (el.value !== value) {
                el.value = value;
            }
        }
    }

    // ── Global filters ──────────────────────────────────────────
    get hasActiveFilters() {
        const f = this.state.filters;
        return !!(f.date_from || f.date_to || f.class_id);
    }

    onGlobalFilterChange(key, ev) {
        const filters = this.state.filters;
        filters[key] = ev.target.value || "";
        // keep the range valid
        if (filters.date_from && filters.date_to && filters.date_from > filters.date_to) {
            if (key === "date_from") {
                filters.date_to = filters.date_from;
            } else {
                filters.date_from = filters.date_to;
            }
        }
        this.load({ silent: true });
    }

    clearGlobalFilters() {
        Object.assign(this.state.filters, { date_from: "", date_to: "", class_id: "" });
        this.load({ silent: true });
    }

    getAttendanceDate(facultyId) {
        return this.state.attendanceDates[facultyId] || "";
    }

    onAttendanceDateChange(facultyId, ev) {
        this.state.attendanceDates[facultyId] = ev.target.value || "";
    }

    clearAttendanceFilter(facultyId) {
        this.state.attendanceDates[facultyId] = "";
    }

    // ── Attendance Overview chart: date range ───────────────────
    getAttendanceRange(facultyId) {
        return this.state.attendanceRanges[facultyId] || { from: "", to: "" };
    }

    onAttendanceRangeChange(facultyId, key, ev) {
        const range = { ...this.getAttendanceRange(facultyId) };
        range[key] = ev.target.value || "";
        if (range.from && range.to && range.from > range.to) {
            if (key === "from") {
                range.to = range.from;
            } else {
                range.from = range.to;
            }
        }
        // Chart + legend re-render automatically via onPatched
        this.state.attendanceRanges[facultyId] = range;
    }

    clearAttendanceRange(facultyId) {
        this.state.attendanceRanges[facultyId] = { from: "", to: "" };
    }

    getFilteredAttendance(faculty) {
        const records = faculty?.attendance_records || [];
        const date = this.getAttendanceDate(faculty?.faculty?.id);
        return date ? records.filter((record) => record.date === date) : records;
    }

    getOverviewAttendance(faculty) {
        const records = faculty?.attendance_records || [];
        const { from, to } = this.getAttendanceRange(faculty?.faculty?.id);
        if (!from && !to) {
            return records;
        }
        // record.date is "YYYY-MM-DD", so string comparison is safe
        return records.filter(
            (r) => r.date && (!from || r.date >= from) && (!to || r.date <= to)
        );
    }

    _computeAttendanceSummary(rows) {
        const summary = {
            total: rows.length,
            present: 0,
            absent: 0,
            late: 0,
            excused: 0,
            rate: 0,
        };
        for (const row of rows) {
            const status = (row.status || "").toLowerCase().trim();
            if (status === "present") {
                summary.present++;
            } else if (status === "absent") {
                summary.absent++;
            } else if (status === "late") {
                summary.late++;
            } else if (status === "excused") {
                summary.excused++;
            }
        }
        if (summary.total) {
            summary.rate =
                Math.round(
                    ((summary.present + summary.late) * 1000) /
                    summary.total
                ) / 10;
        }
        return summary;
    }

    getAttendanceSummary(faculty) {
        const rows = this.getOverviewAttendance(faculty);
        return this._computeAttendanceSummary(rows);
    }

    getAttendanceDateSummary(faculty) {
        const rows = this.getFilteredAttendance(faculty);
        return this._computeAttendanceSummary(rows);
    }

    getClassChartData(faculty) {
        const classes = faculty?.classes || [];
        return JSON.stringify({
            labels: classes.map((item) => item.name || "—"),
            values: classes.map((item) => Number(item.students) || 0),
        });
    }

    toggleFaculty(facultyId) {
        this.state.expandedId =
            this.state.expandedId === facultyId ? null : facultyId;
    }

    openRecord(model, resId) {
        if (!resId) {
            return;
        }
        this.action.doAction({
            type: "ir.actions.act_window",
            res_model: model,
            res_id: resId,
            views: [[false, "form"]],
            target: "current",
        });
    }

    openList(name, model, domain) {
        this.action.doAction({
            type: "ir.actions.act_window",
            name,
            res_model: model,
            views: [
                [false, "list"],
                [false, "form"],
            ],
            domain: domain || [],
            target: "current",
        });
    }

    onFaculty() {
        this.action.doAction("education_core.hr_employee_action_faculty");
    }

    onClasses() {
        this.openList("Classes / Sections", "education.class", []);
    }

    onStudents() {
        this.openList("Students", "education.enrollment", [["state", "in", ["active", "suspended"]]]);
    }

    openClassStudents(classId) {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "Class Roster",
            res_model: "education.enrollment",
            views: [
                [false, "list"],
                [false, "form"],
            ],
            domain: [
                ["class_id", "=", classId],
                ["state", "=", "active"],
            ],
            target: "current",
        });
    }

    _renderAllCharts() {
        if (!window.Chart || this.state.loading) {
            return;
        }

        // Faculty individual view
        if (this.state.data.is_faculty && this.state.data.faculty_data) {
            const faculty = this.state.data.faculty_data;
            const attCanvas = document.querySelector(".o_edu_faculty_dashboard .o_edu_attendance_canvas");
            if (attCanvas) {
                this.renderAttendanceChart(attCanvas, faculty);
            }
            const classCanvas = document.querySelector(".o_edu_faculty_dashboard .o_edu_class_chart");
            if (classCanvas) {
                this.renderClassChart(classCanvas, faculty);
            }
            return;
        }

        // Admin / manager view with expanded faculty
        const faculties = this.state.data.admin_data?.faculties || [];
        if (this.state.expandedId) {
            const activeFaculty = faculties.find((f) => f.faculty.id === this.state.expandedId);
            if (activeFaculty) {
                const attCanvas = document.querySelector(`.o_edu_attendance_canvas[data-faculty-id="${this.state.expandedId}"]`);
                if (attCanvas) {
                    this.renderAttendanceChart(attCanvas, activeFaculty);
                }
                const classCanvas = document.querySelector(`.o_edu_class_chart[data-faculty-id="${this.state.expandedId}"]`);
                if (classCanvas) {
                    this.renderClassChart(classCanvas, activeFaculty);
                }
            }
        }
    }

    renderAttendanceChart(canvas, faculty) {
        if (!window.Chart || !canvas || !faculty) {
            return;
        }

        const facultyId = faculty.faculty.id;
        const chartKey = `attendance_${facultyId}`;
        const summary = this.getAttendanceSummary(faculty);
        const present = summary.present || 0;
        const late = summary.late || 0;
        const absent = summary.absent || 0;
        const excused = summary.excused || 0;

        let chart = this.chartInstances.get(chartKey);
        if (chart && chart.canvas !== canvas) {
            chart.destroy();
            chart = null;
        }

        if (chart) {
            chart.data.datasets[0].data = [present, late, absent, excused];
            chart.update();
            return;
        }

        const newChart = new Chart(canvas, {
            type: "doughnut",
            data: {
                labels: ["Present", "Late", "Absent", "Excused"],
                datasets: [{
                    data: [present, late, absent, excused],
                    backgroundColor: ["#10b981", "#f59e0b", "#ef4444", "#8b5cf6"],
                    borderWidth: 0,
                }],
            },
            options: {
                maintainAspectRatio: false,
                cutout: "65%",
                plugins: { legend: { display: false } },
            },
        });

        this.chartInstances.set(chartKey, newChart);
    }

    renderClassChart(canvas, faculty) {
        if (!window.Chart || !canvas || !faculty) {
            return;
        }

        const classes = faculty.classes || [];
        if (!classes.length) {
            return;
        }

        const facultyId = faculty.faculty.id;
        const chartKey = `class_${facultyId}`;
        const labels = classes.map((item) => item.name || "—");
        const values = classes.map((item) => Number(item.students) || 0);

        let chart = this.chartInstances.get(chartKey);
        if (chart && chart.canvas !== canvas) {
            chart.destroy();
            chart = null;
        }

        if (chart) {
            chart.data.labels = labels;
            chart.data.datasets[0].data = values;
            chart.update();
            return;
        }

        const newChart = new Chart(canvas, {
            type: "bar",
            data: {
                labels,
                datasets: [{
                    label: "Students",
                    data: values,
                    backgroundColor: "#3b82f6",
                    hoverBackgroundColor: "#2563eb",
                    borderRadius: 4,
                    maxBarThickness: 36,
                }],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: (context) => {
                                const val = context.parsed?.y ?? context.raw ?? 0;
                                return ` ${val} student${val === 1 ? "" : "s"}`;
                            },
                        },
                    },
                },
                scales: {
                    x: {
                        grid: { display: false },
                        ticks: {
                            font: { size: 10 },
                            autoSkip: false,
                            maxRotation: 45,
                            minRotation: 0,
                        },
                    },
                    y: {
                        beginAtZero: true,
                        ticks: {
                            precision: 0,
                            font: { size: 10 },
                        },
                        grid: {
                            color: "#f1f5f9",
                        },
                    },
                },
            },
        });

        this.chartInstances.set(chartKey, newChart);
    }
}

registry
    .category("actions")
    .add("education_dashboard.faculty_dashboard", EduFacultyDashboard);