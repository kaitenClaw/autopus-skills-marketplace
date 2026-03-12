const { DestinyBoard, DestinyConfigBuilder, DayTimeGround, ConfigType, Gender, StarDerivative } = require('fortel-ziweidoushu');

/**
 * 紫微斗數排盤技能
 * 
 * 使用方法:
 * const ziwei = require('./index');
 * const result = ziwei.calculateDestiny({
 *   year: 1996,
 *   month: 11,
 *   day: 23,
 *   hour: 11,
 *   gender: '男',
 *   calendar: 'solar' // 'solar' 公曆 或 'lunar' 農曆
 * });
 */

/**
 * 計算真太陽時（簡化版，同文墨天機一致）
 * 文墨天機將中國、香港、台北歸為同一時區，做統一調整
 * @param {number} clockHour - 鐘錶時間（24小時制）
 * @param {string} location - 地點
 * @returns {number} - 調整後嘅時辰索引（0-11）
 */
function getTrueSolarTimeIndex(clockHour, location = '香港') {
  // 簡化版：中國時區（包括香港、北京、台北、廣州等）統一調整
  // 文墨天機做法：11:00 -> 10:56（減約4分鐘）
  const chinaCities = ['香港', '澳門', '北京', '上海', '廣州', '深圳', '台北', '台灣', '烏魯木齊'];
  
  let adjustedHour = clockHour;
  
  if (chinaCities.includes(location)) {
    // 中國時區城市不做固定分鐘偏移，避免 11:00 被錯判成巳時
    // （文墨天機的真太陽時會因日期而變化，不能用固定 -4 分鐘）
    adjustedHour = clockHour;
  } else {
    // 其他地點用精確經度計算
    const longitude = getLongitude(location);
    const beijingLongitude = 120;
    const diffMinutes = (beijingLongitude - longitude) * 4;
    adjustedHour = clockHour - (diffMinutes / 60);
  }
  
  // 處理跨日情況
  if (adjustedHour < 0) adjustedHour += 24;
  if (adjustedHour >= 24) adjustedHour -= 24;
  
  // 轉換為時辰索引
  if (adjustedHour >= 23 || adjustedHour < 1) return 0; // 子時
  else if (adjustedHour >= 1 && adjustedHour < 3) return 1; // 丑時
  else if (adjustedHour >= 3 && adjustedHour < 5) return 2; // 寅時
  else if (adjustedHour >= 5 && adjustedHour < 7) return 3; // 卯時
  else if (adjustedHour >= 7 && adjustedHour < 9) return 4; // 辰時
  else if (adjustedHour >= 9 && adjustedHour < 11) return 5; // 巳時
  else if (adjustedHour >= 11 && adjustedHour < 13) return 6; // 午時
  else if (adjustedHour >= 13 && adjustedHour < 15) return 7; // 未時
  else if (adjustedHour >= 15 && adjustedHour < 17) return 8; // 申時
  else if (adjustedHour >= 17 && adjustedHour < 19) return 9; // 酉時
  else if (adjustedHour >= 19 && adjustedHour < 21) return 10; // 戌時
  else return 11; // 亥時
}

/**
 * 獲取地點經度
 * @param {string} location - 地點名稱
 * @returns {number} - 經度
 */
function getLongitude(location) {
  const locations = {
    '香港': 114.2,
    '澳門': 113.5,
    '台北': 121.5,
    '台灣': 121.5,
    '北京': 116.4,
    '上海': 121.5,
    '廣州': 113.3,
    '深圳': 114.1,
    '東莞': 113.7,
    '成都': 104.1,
    '重慶': 106.5,
    '武漢': 114.3,
    '南京': 118.8,
    '杭州': 120.2,
    '新加坡': 103.8,
    '吉隆坡': 101.7,
    '曼谷': 100.5,
  };
  return locations[location] || 120; // 默認北京時間
}

/**
 * 解析自然語言輸入
 * @param {string} text - 用戶輸入
 * @returns {object|null} - 解析後嘅參數
 */
function parseInput(text) {
  const result = {
    year: null,
    month: null,
    day: null,
    hour: null,
    gender: Gender.M,
    calendar: 'solar',
    isLeapMonth: false,
    location: '香港', // 默認香港
    useTrueSolarTime: true // 默認使用真太陽時
  };

  // 性別檢測
  if (text.includes('女') || text.includes('陰')) {
    result.gender = Gender.F;
  }

  // 農曆檢測
  if (text.includes('農曆') || text.includes('舊曆') || text.includes('陰曆')) {
    result.calendar = 'lunar';
  }

  // 日期解析 - 支援多種格式
  // 格式1: 1996年11月23日 或 1996-11-23 (公曆)
  if (result.calendar === 'solar') {
    const dateMatch1 = text.match(/(\d{4})[年\.\/-](\d{1,2})[月\.\/-](\d{1,2})/);
    if (dateMatch1) {
      result.year = parseInt(dateMatch1[1]);
      result.month = parseInt(dateMatch1[2]);
      result.day = parseInt(dateMatch1[3]);
    }
  }

  // 農曆日期解析
  // 格式: 農曆1996年十月十三日 或 1996年10月13日（配合農曆關鍵字）
  if (result.calendar === 'lunar') {
    // 提取年份
    const yearMatch = text.match(/(\d{4})[年]/);
    if (yearMatch) {
      result.year = parseInt(yearMatch[1]);
    }
    
    // 提取月份（支援「十」、「十一」、「十二」或數字）
    // 匹配: 十月、十一月、十二月、或 10月、11月、12月
    let monthMatch = text.match(/(十|十一|十二|十月|十一月|十二月|\d{1,2})[月]/);
    if (monthMatch) {
      let monthStr = monthMatch[1];
      // 處理中文月份
      if (monthStr === '十' || monthStr === '十月') result.month = 10;
      else if (monthStr === '十一' || monthStr === '十一月') result.month = 11;
      else if (monthStr === '十二' || monthStr === '十二月') result.month = 12;
      else {
        result.month = parseInt(monthStr);
      }
    }
    
    // 提取日期（支援「十」、「二十」、「三十」或數字）
    // 匹配: 十日、十一日...十九日、二十日、二十一日...二十九日、三十日、或 10日、11日...
    let dayMatch = text.match(/(十[一二三四五六七八九]?|二十[一二三四五六七八九]?|三十|\d{1,2})[日]/);
    if (dayMatch) {
      let dayStr = dayMatch[1];
      // 中文數字映射
      const chineseNums = {
        '一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
        '六': 6, '七': 7, '八': 8, '九': 9
      };
      // 處理中文日期
      if (dayStr === '十') result.day = 10;
      else if (dayStr === '二十') result.day = 20;
      else if (dayStr === '三十') result.day = 30;
      else if (dayStr.startsWith('二十')) {
        if (dayStr === '二十') result.day = 20;
        else {
          const num = dayStr.replace('二十', '');
          result.day = 20 + (chineseNums[num] || parseInt(num) || 0);
        }
      } else if (dayStr.startsWith('十')) {
        if (dayStr === '十') result.day = 10;
        else {
          const num = dayStr.replace('十', '');
          result.day = 10 + (chineseNums[num] || parseInt(num) || 0);
        }
      } else {
        result.day = parseInt(dayStr);
      }
    }
  }

  // 地點解析
  for (const [loc, _] of Object.entries({
    '香港': 114.2, '澳門': 113.5, '台北': 121.5, '台灣': 121.5,
    '北京': 116.4, '上海': 121.5, '廣州': 113.3, '深圳': 114.1,
    '東莞': 113.7, '成都': 104.1, '重慶': 106.5, '武漢': 114.3,
    '南京': 118.8, '杭州': 120.2, '新加坡': 103.8, '吉隆坡': 101.7,
    '曼谷': 100.5
  })) {
    if (text.includes(loc)) {
      result.location = loc;
      break;
    }
  }

  // 時間解析 - 24小時制轉時辰索引
  // 格式1: 11點、11時、11:00 (24小時制)
  const timeMatch1 = text.match(/(\d{1,2})[:點時](\d{2})?/);
  if (timeMatch1) {
    const hour24 = parseInt(timeMatch1[1]);
    const minute = timeMatch1[2] ? parseInt(timeMatch1[2]) : 0;
    const clockHourDecimal = hour24 + (minute / 60);
    // 使用真太陽時索引計算
    result.hour = getTrueSolarTimeIndex(clockHourDecimal, result.location);
    result.clockHour = hour24; // 保存原始鐘錶時間
    result.clockMinute = minute;
  }

  // 格式2: 中文時辰
  const timeMap = {
    '子': 0, '丑': 1, '寅': 2, '卯': 3, '辰': 4, '巳': 5,
    '午': 6, '未': 7, '申': 8, '酉': 9, '戌': 10, '亥': 11
  };
  for (const [chin, idx] of Object.entries(timeMap)) {
    if (text.includes(chin + '時') || text.includes(chin + '點')) {
      result.hour = idx;
      break;
    }
  }

  // 檢查是否成功解析
  if (!result.year || !result.month || !result.day) {
    return null;
  }

  return result;
}

/**
 * 獲取時辰對象
 * @param {number} hourIndex - 時辰索引 (0-11)
 * @returns {DayTimeGround} - 時辰對象
 */
function getDayTimeGround(hourIndex) {
  // 使用 DayTimeGround.get 而不是 getByIndex
  return DayTimeGround.get(hourIndex);
}

/**
 * 獲取時辰名稱
 * @param {number} hourIndex - 時辰索引 (0-11)
 * @returns {string} - 時辰名稱
 */
function getTimeGroundName(hourIndex) {
  const names = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥'];
  return names[hourIndex] + '時';
}

/**
 * 計算紫微斗數命盤
 * @param {object} params - 排盤參數
 * @returns {object} - 排盤結果
 */
function calculateDestiny(params) {
  const { year, month, day, hour, gender, calendar, isLeapMonth } = params;

  // 構建配置
  let config;
  if (calendar === 'lunar') {
    config = DestinyConfigBuilder.withlunar({
      year,
      month,
      day,
      isLeapMonth: isLeapMonth || false,
      bornTimeGround: getDayTimeGround(hour || 6), // 默認午時
      configType: ConfigType.SKY,
      gender
    });
  } else {
    config = DestinyConfigBuilder.withSolar({
      year,
      month,
      day,
      bornTimeGround: getDayTimeGround(hour || 6),
      configType: ConfigType.SKY,
      gender
    });
  }

  const board = new DestinyBoard(config);

  // 獲取四化飛星
  const derivativeMap = board.bornStarDerivativeMap;
  const wealthStar = derivativeMap.get(StarDerivative.WEALTHINESS);
  const powerStar = derivativeMap.get(StarDerivative.POWER);
  const fameStar = derivativeMap.get(StarDerivative.FAME);
  const problemStar = derivativeMap.get(StarDerivative.PROBLEM);

  // 構建結果
  const result = {
    basic: {
      gender: gender === Gender.M ? '男' : '女',
      element: board.element.toString(),
      destinyMaster: board.destinyMaster.toString(),
      bodyMaster: board.bodyMaster.toString(),
      startControl: board.startControl.toString(),
      calendar: calendar === 'lunar' ? '農曆' : '公曆',
      birthDate: `${year}年${month}月${day}日`,
      birthTime: getTimeGroundName(hour || 6)
    },
    derivatives: {
      wealth: wealthStar.toString(),
      power: powerStar.toString(),
      fame: fameStar.toString(),
      problem: problemStar.toString()
    },
    palaces: []
  };

  // 獲取十二宮資料 (注意：Fortel 使用「事業」而非「官祿」)
  const templeNames = ['命宮', '父母', '福德', '田宅', '事業', '交友', '遷移', '疾厄', '財帛', '子女', '夫妻', '兄弟'];
  
  for (const templeName of templeNames) {
    const cell = board.cells.find(c => {
      // 檢查 temples 數組中是否有匹配的宮位名稱
      return c.temples.some(t => {
        const tStr = t.toString ? t.toString() : String(t);
        return tStr === templeName;
      });
    });
    
    if (cell) {
      const allStars = [...cell.majorStars, ...cell.minorStars];
      const starNames = allStars.map(s => s.toString());
      
      // 檢查四化
      const starDerivatives = [];
      for (const star of starNames) {
        const derivs = [];
        if (star === wealthStar.toString()) derivs.push('祿');
        if (star === powerStar.toString()) derivs.push('權');
        if (star === fameStar.toString()) derivs.push('科');
        if (star === problemStar.toString()) derivs.push('忌');
        starDerivatives.push(derivs);
      }

      result.palaces.push({
        name: templeName,
        ground: cell.ground.toString(),
        ageRange: `${cell.ageStart}-${cell.ageEnd}`,
        stars: starNames,
        derivatives: starDerivatives,
        lifeStage: cell.lifeStage ? cell.lifeStage.toString() : ''
      });
    }
  }

  return result;
}

/**
 * 格式化輸出為可讀文字
 * @param {object} result - 排盤結果
 * @returns {string} - 格式化後嘅文字
 */
function formatResult(result) {
  let output = '';
  
  output += '═══ 紫微斗數命盤 ═══\n\n';
  
  // 基本資料
  output += '【基本資料】\n';
  output += `性別: ${result.basic.gender}\n`;
  output += `生日: ${result.basic.calendar} ${result.basic.birthDate}\n`;
  output += `時辰: ${result.basic.birthTime}\n`;
  output += `五行局: ${result.basic.element}\n`;
  output += `命主: ${result.basic.destinyMaster}\n`;
  output += `身主: ${result.basic.bodyMaster}\n`;
  output += `子斗: ${result.basic.startControl}\n\n`;

  // 四化飛星
  output += '【四化飛星】\n';
  output += `祿: ${result.derivatives.wealth}\n`;
  output += `權: ${result.derivatives.power}\n`;
  output += `科: ${result.derivatives.fame}\n`;
  output += `忌: ${result.derivatives.problem}\n\n`;

  // 十二宮
  output += '【十二宮詳情】\n';
  for (const palace of result.palaces) {
    let line = `${palace.name}(${palace.ground})[${palace.ageRange}歲]`;
    
    if (palace.stars.length > 0) {
      const starStrs = palace.stars.map((star, idx) => {
        const derivs = palace.derivatives[idx];
        const derivStr = derivs && derivs.length > 0 ? `(${derivs.join(',')})` : '';
        return star + derivStr;
      });
      line += `: ${starStrs.join(', ')}`;
    } else {
      line += ': (無主星)';
    }
    
    output += line + '\n';
  }

  return output;
}

/**
 * 主入口 - 處理自然語言輸入
 * @param {string} input - 用戶輸入
 * @returns {string} - 排盤結果文字
 */
function process(input) {
  const params = parseInput(input);
  
  if (!params) {
    return '無法解析輸入，請使用格式：「1996年11月23日11點男」或「農曆1996年十月十三日午時女」';
  }

  try {
    const result = calculateDestiny(params);
    return formatResult(result);
  } catch (error) {
    return `排盤出錯: ${error.message}`;
  }
}

// 導出功能
module.exports = {
  parseInput,
  calculateDestiny,
  formatResult,
  process
};

// 如果直接運行此文件，進行測試
if (require.main === module) {
  const testInput = '1996年11月23日11點男';
  console.log('測試輸入:', testInput);
  console.log(process(testInput));
}
