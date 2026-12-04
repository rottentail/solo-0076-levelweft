const API = '/levelweft/api/';

function localField(field) {
  const prefix = field?.split(/[.[]/)[0];
  return ({recipe:'配方', title:'题名', bounds:'采样范围', sources:'场分量', grid:'采样格点',
    thresholds:'等值级', windows:'留白窗', view:'取景', sheet:'画幅', ink:'落墨',
    body:'请求', point:'坐标', threshold_index:'等值级', version:'配方版本'})[prefix];
}

async function fetchResult(path, options = {}) {
  let response;
  try {
    response = await fetch(API + path, options);
  } catch (error) {
    if (error.name === 'AbortError') throw error;
    throw new Error('连接工作台失败，请检查服务后重试。');
  }
  if (!response.ok) {
    const info = await response.json().catch(() => ({}));
    const field = localField(info.field);
    throw new Error(`${field ? `${field}：` : ''}${info.message ?? '处理失败，请重试。'}`);
  }
  return response;
}

export async function get(path) {
  return (await fetchResult(path)).json();
}

export function post(path, body, signal) {
  return fetchResult(path, {method: 'POST', signal, headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(body)});
}

export async function postJson(path, body, signal) {
  return (await post(path, body, signal)).json();
}
