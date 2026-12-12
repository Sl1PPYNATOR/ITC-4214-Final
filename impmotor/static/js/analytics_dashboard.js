$(function () {
  const $form = $("#analyticsFilterForm");
  const $startInput = $("#id_start_date");
  const $endInput = $("#id_end_date");
  const $categorySelect = $("#id_category");
  const apiUrl = $form.data("api-url");

  // Keep references to Chart.js chart instances so we can destroy them before re-rendering
  let ordersRevenueChart = null;
  let registrationsChart = null;


  function renderCharts(data) {
    const labels = data.timeseries.labels;

    // Dual-axis line chart: Revenue and Order count
    const orCtx = $("#ordersRevenueChart").get(0).getContext("2d");
    if (ordersRevenueChart) {
      ordersRevenueChart.destroy();
    }
    ordersRevenueChart = new Chart(orCtx, {
      type: "line",
      data: {
        labels: labels,
        datasets: [
          {
            label: "Revenue ($)",
            data: data.timeseries.revenue,
            yAxisID: "yRevenue",
            tension: 0.25
          },
          {
            label: "Orders",
            data: data.timeseries.orders,
            yAxisID: "yOrders",
            tension: 0.25
          }
        ]
      },
      options: {
        responsive: true,
        scales: {
          yRevenue: { type: "linear", position: "left" },
          yOrders: {
            type: "linear",
            position: "right",
            grid: { drawOnChartArea: false },
            ticks: { precision: 0 }
          }
        }
      }
    });

    // Bar chart: daily new user registrations
    const regCtx = $("#registrationsChart").get(0).getContext("2d");
    if (registrationsChart) {
      registrationsChart.destroy();
    }
    registrationsChart = new Chart(regCtx, {
      type: "bar",
      data: {
        labels: labels,
        datasets: [
          {
            label: "New Users",
            data: data.timeseries.new_users
          }
        ]
      },
      options: {
        responsive: true,
        scales: {
          y: { beginAtZero: true, ticks: { precision: 0 } }
        }
      }
    });
  }


  function renderTables(data) {
    // Top 5 best-selling brands
    const $topSellingBody = $("#topSellingBody");
    if (data.top_selling_brands && data.top_selling_brands.length) {
      const rows = data.top_selling_brands.map(function (item) {
        const countryHtml = item.country
          ? '<small class="text-muted">' + item.country + "</small>"
          : "";
        return (
          "<tr>" +
          '<td><div class="fw-semibold">' + item.name + "</div>" + countryHtml + "</td>" +
          '<td class="text-end">' + item.units_sold + "</td>" +
          '<td class="text-end">$' + Number(item.revenue).toFixed(2) + "</td>" +
          "</tr>"
        );
      });
      $topSellingBody.html(rows.join(""));
    } else {
      $topSellingBody.html('<tr><td colspan="3" class="text-center text-muted py-3">No brand sales in this period.</td></tr>');
    }

    // Top 5 highest-rated vehicles
    const $topRatedBody = $("#topRatedBody");
    if (data.top_rated.length) {
      const rows = data.top_rated.map(function (item) {
        return (
          "<tr>" +
          '<td><div class="fw-semibold">' + item.title + '</div><small class="text-muted">' + item.brand + "</small></td>" +
          '<td class="text-end">' + item.avg_rating + " / 5</td>" +
          '<td class="text-end">' + item.review_count + "</td>" +
          "</tr>"
        );
      });
      $topRatedBody.html(rows.join(""));
    } else {
      $topRatedBody.html('<tr><td colspan="3" class="text-center text-muted py-3">No rated vehicles found.</td></tr>');
    }

    // Vehicles with no views or no orders
    const $zeroBody = $("#zeroEngagementBody");
    if (data.zero_engagement.length) {
      const rows = data.zero_engagement.map(function (item) {
        return (
          "<tr>" +
          '<td class="fw-semibold">' + item.title + "</td>" +
          "<td>" + item.brand + "</td>" +
          '<td class="text-end">' + item.views + "</td>" +
          '<td class="text-end">' + item.orders + "</td>" +
          "</tr>"
        );
      });
      $zeroBody.html(rows.join(""));
    } else {
      $zeroBody.html(
        '<tr><td colspan="4" class="text-center text-muted py-3">All matching vehicles have both views and orders.</td></tr>'
      );
    }
  }

  // Fetches aggregated analytics and updates the UI
  function loadAnalytics() {
    if (!apiUrl) {
      return;
    }

    $.ajax({
      url: apiUrl,
      method: "GET",
      dataType: "json",
      data: {
        start_date: $startInput.val(),
        end_date: $endInput.val(),
        category: $categorySelect.val()
      }
    }).done(function (data) {
      // Update top KPI summary cards
      $("#kpiOrders").text(data.summary.total_orders);
      $("#kpiRevenue").text("$" + Number(data.summary.total_revenue).toFixed(2));
      $("#kpiUsers").text(data.summary.new_users);

      // Redraw with the filtered dataset
      renderCharts(data);
      renderTables(data);
    });
  }

  // Intercept form submission so filters reload data asynchronously
  $form.on("submit", function (event) {
    event.preventDefault();
    loadAnalytics();
  });

  loadAnalytics();
});