import pandas as pd
import numpy as np
from itertools import product
from backtester_long import BacktesterLong
from utils import logger
import argparse
import time
from tabulate import tabulate

def run_long_grid_search(data_path, combinations):
    results = []
    total = len(combinations)
    
    logger.info(f"开始做多策略 (Long) 深度网格搜索，总组合数: {total}")
    start_time = time.time()
    
    for i, combo in enumerate(combinations):
        # combo = (period, multi, threshold, tp, offset)
        params = {
            "period": int(combo[0]),
            "vol_multiplier": combo[1],
            "pct_threshold": combo[2],
            "tp_type": "固定百分比",
            "fixed_tp": combo[3],
            "stop_offset": combo[4]
        }
        
        # 使用做多回测引擎
        tester = BacktesterLong(data_path=data_path, strategy_params=params)
        summary = tester.run(silent=True)
        
        if summary['total_trades'] == 0:
            continue
            
        res = {
            "period": params["period"],
            "multiplier": params["vol_multiplier"],
            "threshold": params["pct_threshold"],
            "tp": params["fixed_tp"],
            "offset": params["stop_offset"],
            **summary
        }
        results.append(res)
        
        if (i + 1) % 100 == 0:
            elapsed = time.time() - start_time
            msg = f"进度: {i+1}/{total} | 已耗时: {elapsed:.1f}s"
            logger.info(msg)
            
    df_results = pd.DataFrame(results)
    
    if not df_results.empty:
        df_results['pf_score'] = df_results['profit_factor'].replace([np.inf, -np.inf], 10.0)
        # 按 ROI 降序排列
        df_results = df_results.sort_values(by="roi", ascending=False)
    
    end_time = time.time()
    logger.info(f"做多网格搜索完成! 总耗时: {end_time - start_time:.1f}s")
    
    return df_results

def main():
    parser = argparse.ArgumentParser(description="做多策略 (Long) 全排列参数最优化")
    parser.add_argument("--data", type=str, required=True, help="历史K线数据路径")
    parser.add_argument("--top", type=int, default=15, help="显示前N个最优解")
    args = parser.parse_args()
    
    # 针对做多(Long)策略定义全排列搜索范围
    period_range = [150, 180, 200, 220]        # 均线周期 (SMMA)
    multi_range = [4.0, 5.0, 6.0, 7.0]         # 阳线成交量倍数
    threshold_range = [0.5, 0.8, 1.0, 1.2]     # K线贴近均线的距离容忍度
    tp_range = [1.2, 1.5, 1.7, 2.0]            # 止盈百分比
    offset_range = [0.5, 0.8, 1.1]             # 止损离最低点偏移量 (USDT)
    
    # 构建所有组合 (4*4*4*4*3 = 768 组)
    combinations = list(product(period_range, multi_range, threshold_range, tp_range, offset_range))
    
    df = run_long_grid_search(args.data, combinations)
    
    if df.empty:
        print("未找到任何有交易的做多参数组合。")
        return

    print("\n" + "="*100)
    print(f"Top {args.top} 最佳做多 (Long) 参数组合 (基于 ROI 降序)")
    print("="*100)
    
    show_cols = ["period", "multiplier", "threshold", "tp", "offset", "roi", "win_rate", "total_trades", "profit_factor", "max_drawdown"]
    top_results = df[show_cols].head(args.top)
    print(tabulate(top_results, headers="keys", tablefmt="simple_outline", showindex=False))
    
    output_file = "grid_search_sol_long_best.csv"
    df.to_csv(output_file, index=False)
    print(f"\n所有做多网格结果已保存至: {output_file}")
    
    best = df.iloc[0]
    print("\n" + "*"*50)
    print("🟢 最佳做多 (Long) 组合配置建议：")
    print(f"SMMA_PERIOD = {int(best['period'])}")
    print(f"VOL_MULTIPLIER = {best['multiplier']}")
    print(f"PCT_THRESHOLD = {best['threshold']}")
    print(f"FIXED_TP = {best['tp']} (%)")
    print(f"STOP_OFFSET = {best['offset']} (USDT)")
    print("*"*50)

if __name__ == "__main__":
    main()
