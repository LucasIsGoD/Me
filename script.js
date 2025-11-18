document.addEventListener('DOMContentLoaded', () => {
    const API_BASE_URL = 'http://127.0.0.1:5001';
    const authContainer = document.getElementById('auth-container');
    const dashboardContainer = document.getElementById('dashboard-container');

    // Check if the user is authenticated
    fetch(`${API_BASE_URL}/api/check_auth`, { credentials: 'include' })
        .then(response => response.json())
        .then(data => {
            if (data.logged_in) {
                authContainer.style.display = 'none';
                dashboardContainer.style.display = 'block';
                loadDashboard();
            } else {
                authContainer.style.display = 'block';
                dashboardContainer.style.display = 'none';
            }
        });

    function loadDashboard() {
        // Fetch and display KPIs, then generate recommendations
        fetch(`${API_BASE_URL}/api/kpis`, { credentials: 'include' })
            .then(response => response.json())
            .then(data => {
                // Populate KPI cards
                document.getElementById('total-followers').textContent = data.total_followers;
                document.getElementById('engagement-rate').textContent = `${data.engagement_rate}%`;
                document.getElementById('avg-likes').textContent = data.avg_likes;
                document.getElementById('avg-comments').textContent = data.avg_comments;

                // Generate recommendations from the same data
                const recommendationsContent = document.getElementById('recommendations-content');
                let recommendations = '';
                if (data.engagement_rate < 2) {
                    recommendations += '<p>Tu tasa de engagement es un poco baja. Intenta publicar contenido más interactivo como preguntas o encuestas.</p>';
                } else {
                    recommendations += '<p>¡Excelente tasa de engagement! Sigue así publicando contenido de calidad.</p>';
                }
                if (data.avg_comments < 10) {
                    recommendations += '<p>Para aumentar los comentarios, intenta hacer preguntas en tus publicaciones y responder a los comentarios que recibes.</p>';
                }
                recommendationsContent.innerHTML = recommendations;
            });

        // Fetch and render follower growth chart
        fetch(`${API_BASE_URL}/api/follower_growth`, { credentials: 'include' })
            .then(response => response.json())
            .then(data => {
                const ctx = document.getElementById('follower-growth-chart').getContext('2d');
                new Chart(ctx, {
                    type: 'line',
                    data: {
                        labels: data.map(item => item.date),
                        datasets: [{
                            label: 'Crecimiento de Seguidores',
                            data: data.map(item => item.followers),
                            borderColor: '#d62976',
                            backgroundColor: 'rgba(214, 41, 118, 0.2)',
                            fill: true,
                            tension: 0.4
                        }]
                    },
                    options: {
                        scales: {
                            x: { ticks: { color: '#e0e0e0' }, grid: { color: '#333' } },
                            y: { ticks: { color: '#e0e0e0' }, grid: { color: '#333' } }
                        },
                        plugins: { legend: { labels: { color: '#e0e0e0' } } }
                    }
                });
            });

        // Fetch and render best performing posts chart
    fetch(`${API_BASE_URL}/api/best_performing_posts`, { credentials: 'include' })
            .then(response => response.json())
            .then(data => {
                const ctx = document.getElementById('best-posts-chart').getContext('2d');
                new Chart(ctx, {
                    type: 'bar',
                    data: {
                        labels: data.map(post => post.post_url.split('/').pop().substring(0, 15)),
                        datasets: [{
                            label: 'Likes',
                            data: data.map(post => post.likes),
                            backgroundColor: '#962fbf'
                        }, {
                            label: 'Comentarios',
                            data: data.map(post => post.comments),
                            backgroundColor: '#fa7e1e'
                        }]
                    },
                    options: {
                        scales: {
                            x: { ticks: { color: '#e0e0e0' }, grid: { color: '#333' } },
                            y: { ticks: { color: '#e0e0e0' }, grid: { color: '#333' } }
                        },
                        plugins: { legend: { labels: { color: '#e0e0e0' } } }
                    }
                });
            });
    }
});
