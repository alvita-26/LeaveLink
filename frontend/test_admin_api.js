// Test script to check API connectivity
const testAPI = async () => {
  try {
    console.log('Testing API endpoints...');
    
    // Test stats endpoint
    const statsRes = await fetch('http://localhost:8000/api/student/leaves/stats/', {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Token YOUR_TOKEN_HERE` // You'll need a valid token
      }
    });
    console.log('Stats endpoint response:', statsRes.status, statsRes.statusText);
    const statsData = await statsRes.json();
    console.log('Stats data:', statsData);
    
    // Test all_leaves endpoint
    const leavesRes = await fetch('http://localhost:8000/api/student/leaves/all_leaves/', {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Token YOUR_TOKEN_HERE`
      }
    });
    console.log('All leaves endpoint response:', leavesRes.status, leavesRes.statusText);
    const leavesData = await leavesRes.json();
    console.log('Leaves data:', leavesData);
    
  } catch (error) {
    console.error('Error:', error);
  }
};

testAPI();
