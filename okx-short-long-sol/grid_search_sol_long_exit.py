import pandas as pd
import numpy as np
from itertools import product
from backtester_long import BacktesterLong
from utils import logger
import argparse
import time
from tabulate import tabulate

def run_long_exit_grid_search(data_path, combinations):
    results = []
    total = len(combinations)
    
    logger.info(f"开始做多离场参数深度网格搜索，总组合数: {total}")
    start_time = time.time()
    
    # 锁定最佳入场参数
    best_period = 200
    best_multiplier = 4.0
    best_threshold = 1.2

    for i, combo in enumerate(combinations):
        # combo = (tp, offset)
        params = {
            "period": best_period,
            "vol_multiplier": best_multiplier,
            "pct_threshold": best_threshold,
            "tp_type": "固定百分比",
            "fixed_tp": combo[0],
            "stop_offset": combo[1]
        }
        
        tester = BacktesterLong(data_path=data_path, strategy_params=params)
        summary = tester.run(silent=True)
        
        if summary['total_trades'] == 0:
            continue
            
        res = {
            "tp": round(params["fixed_tp"], 2),
            "offset": round(params["stop_offset"], 2),
            **summary
        }
        results.append(res)
        
        if (i + 1) % 50 == 0:
            elapsed = time.time() - start_time
            msg = f"进度: {i+1}/{total} | 已耗时: {elapsed:.1f}s"
            logger.info(msg)
            
    df_results = pd.DataFrame(results)
    
    if not df_results.empty:
        df_results['pf_score'] = df_results['profit_factor'].replace([np.inf, -np.inf], 10.0)
        # 按照 收益率(ROI) 降序排列，同等收益下按 最大回撤 升序排列
        df_results = df_results.sort_values(by=["roi", "max_drawdown"], ascending=[False, False])
    
    end_time = time.time()
    logger.info(f"做多网格搜索完成! 总耗时: {end_time - start_time:.1f}s")
    
    return df_results

def main():
    parser = argparse.ArgumentParser(description="做多策略离场参数(TP/SL)专项穷举搜索")
    parser.add_argument("--data", type=str, required=True, help="历史K线数据路径")
    parser.add_argument("--top", type=int, default=15, help="显示前N个最优解")
    args = parser.parse_args()
    
    # 定义做多离场参数搜索范围 (细粒度)
    # 止盈比例 %：1.0% 到 3.0%，步长 0.1
    tp_range = np.round(np.arange(1.0, 3.1, 0.1), 2)
    
    # 止损偏移 USDT：0.2 到 2.0，步长 0.1
    offset_range = np.round(np.arange(0.2, 2.1, 0.1), 2)
    
    # 总组合数 = 21 * 19 = 399 种
    combinations = list(product(tp_range, offset_range))
    
    df = run_long_exit_grid_search(args.data, combinations)
    
    if df.empty:
        print("未找到任何有交易的参数组合。")
        return

    print("\n" + "="*100)
    print(f"Top {args.top} 最佳做多离场参数组合 (基于 ROI 降序)")
    print("="*100)
    
    show_cols = ["tp", "offset", "roi", "win_rate", "total_trades", "profit_factor", "max_drawdown"]
    top_results = df[show_cols].head(args.top)
    print(tabulate(top_results, headers="keys", tablefmt="simple_outline", showindex=False))
    
    output_file = "grid_search_sol_long_exit.csv"
    df.to_csv(output_file, index=False)
    print(f"\n所有结果已保存至: {output_file}")
    
    best = df.iloc[0]
    print("\n" + "*"*50)
    print("🛡️ 最优做多 (Long) 离场配置建议 (兼顾低回撤高收益)：")
    print(f"FIXED_TP = {best['tp']} (%)")
    print(f"STOP_OFFSET = {best['offset']} (USDT)")
    print(f"预期表现：ROI = {best['roi']}%, 胜率 = {best['win_rate']}%, 最大回撤 = {best['max_drawdown']}%")
    print("*"*50)

if __name__ == "__main__":
    main()
