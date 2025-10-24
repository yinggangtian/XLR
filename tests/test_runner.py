#!/usr/bin/env python3
"""
小六壬占卜系统 - 统一测试脚本
验证所有API端点的功能并生成测试报告

运行方式：
python tests/test_runner.py [选项]

选项：
  quick    - 快速测试核心功能
  full     - 完整功能测试
  demo     - 运行演示
  report   - 只生成测试报告
"""

import json
import sys
import os
import time
from datetime import datetime
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

try:
    from handlers.qigua_handler import qigua_handler
    from handlers.jiegua_handler import jiegua_handler
    from handlers.find_object_handler import find_object_handler
    from handlers.history_handler import history_handler
    print("✓ 模块导入成功")
except ImportError as e:
    print(f"❌ 模块导入失败: {e}")
    sys.exit(1)


class TestRunner:
    """统一测试运行器"""
    
    def __init__(self):
        self.test_results = {}
        self.start_time = None
        self.end_time = None
        self.report_path = project_root / "TEST_REPORT.md"
        
    def run_test(self, test_name, test_func, *args, **kwargs):
        """运行单个测试并记录结果"""
        print(f"\n{'='*50}")
        print(f"🧪 {test_name}")
        print(f"{'='*50}")
        
        start = time.time()
        try:
            result = test_func(*args, **kwargs)
            end = time.time()
            
            self.test_results[test_name] = {
                "status": "PASS" if result else "FAIL",
                "duration": round(end - start, 3),
                "details": result if isinstance(result, dict) else {"success": bool(result)},
                "timestamp": datetime.now().isoformat()
            }
            
            status = "✅ 通过" if result else "❌ 失败"
            print(f"\n{status} - 耗时: {end-start:.3f}秒")
            return result
            
        except Exception as e:
            end = time.time()
            self.test_results[test_name] = {
                "status": "ERROR",
                "duration": round(end - start, 3),
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
            print(f"\n❌ 错误: {e}")
            return False
    
    def test_qigua_api(self):
        """测试起卦API"""
        request_body = {
            "number1": 3,
            "number2": 5,
            "qigua_time": datetime.now().isoformat(),
            "question_type": "事业",
            "gender": "男"
        }
        
        print(f"请求参数: 报数({request_body['number1']}, {request_body['number2']}), 问题: {request_body['question_type']}")
        
        event = {"body": json.dumps(request_body)}
        response = qigua_handler(event, None)
        
        if response["statusCode"] == 200:
            data = json.loads(response["body"])
            paipan = data["data"]["paipan_result"]
            luogong = paipan["paipan_data"]["liugong"]["luogong_position"]
            gong_name = paipan["paipan_data"]["liugong"][f"gong_{luogong}"]["name"]
            
            print(f"✓ 起卦成功: 落宫 {luogong} - {gong_name}")
            
            # 保存结果供其他测试使用
            self.paipan_result = paipan
            return {
                "success": True,
                "luogong": luogong,
                "gong_name": gong_name,
                "paipan_result": paipan,
                "request": request_body,
                "response": {
                    "statusCode": response["statusCode"],
                    "luogong": luogong,
                    "gong_name": gong_name,
                    "success": data["success"]
                }
            }
        else:
            print(f"✗ 起卦失败: HTTP {response['statusCode']}")
            return {
                "success": False,
                "request": request_body,
                "response": response
            }
    
    def test_jiegua_api(self):
        """测试解卦API"""
        if not hasattr(self, 'paipan_result'):
            print("⚠️ 需要先运行起卦测试")
            return False
            
        request_body = {
            "paipan_result": self.paipan_result,
            "question_type": "事业",
            "gender": "男"
        }
        
        event = {"body": json.dumps(request_body)}
        response = jiegua_handler(event, None)
        
        if response["statusCode"] == 200:
            data = json.loads(response["body"])
            interpretation = data["data"]["interpretation_result"]
            
            print(f"✓ 解卦成功")
            print(f"  用神: {interpretation['yongshen']}")
            print(f"  解读: {interpretation['comprehensive_interpretation'][:100]}...")
            
            return {
                "success": True,
                "yongshen": interpretation['yongshen'],
                "interpretation": interpretation['comprehensive_interpretation'],
                "request": {
                    "question_type": request_body["question_type"],
                    "gender": request_body["gender"],
                    "item_description": "起卦结果数据"
                },
                "response": {
                    "statusCode": response["statusCode"],
                    "yongshen": interpretation['yongshen'],
                    "interpretation": interpretation['comprehensive_interpretation'][:200] + "...",
                    "success": data["success"]
                }
            }
        else:
            print(f"✗ 解卦失败: HTTP {response['statusCode']}")
            return {
                "success": False,
                "request": {
                    "question_type": request_body["question_type"],
                    "gender": request_body["gender"]
                },
                "response": response
            }
    
    def test_find_object_api(self):
        """测试寻物API"""
        if not hasattr(self, 'paipan_result'):
            print("⚠️ 需要先运行起卦测试")
            return False
            
        request_body = {
            "paipan_result": self.paipan_result,
            "item_description": "丢失的钥匙"
        }
        
        event = {"body": json.dumps(request_body)}
        response = find_object_handler(event, None)
        
        if response["statusCode"] == 200:
            data = json.loads(response["body"])
            find_result = data["data"]["find_object_result"]
            
            print(f"✓ 寻物成功")
            print(f"  物品: {request_body['item_description']}")
            print(f"  方位: {find_result['direction_analysis']['primary_direction']}")
            print(f"  概率: {find_result['success_probability']:.1%}")
            
            return {
                "success": True,
                "direction": find_result['direction_analysis']['primary_direction'],
                "probability": find_result['success_probability'],
                "request": {
                    "item_description": request_body["item_description"],
                    "paipan_data": "起卦结果数据"
                },
                "response": {
                    "statusCode": response["statusCode"],
                    "direction": find_result['direction_analysis']['primary_direction'],
                    "probability": f"{find_result['success_probability']:.1%}",
                    "detailed_analysis": find_result['direction_analysis'].get('details', find_result['direction_analysis'].get('description', ''))[:100] + "...",
                    "success": data["success"]
                }
            }
        else:
            print(f"✗ 寻物失败: HTTP {response['statusCode']}")
            return {
                "success": False,
                "request": {
                    "item_description": request_body["item_description"]
                },
                "response": response
            }
    
    def test_error_handling(self):
        """测试错误处理"""
        invalid_requests = [
            {},  # 空请求
            {"number1": 0, "number2": 5},  # 无效报数
            {"number1": 7, "number2": 5},  # 无效报数
            {"number1": "abc", "number2": 5}  # 错误类型
        ]
        
        error_count = 0
        for i, invalid_body in enumerate(invalid_requests):
            event = {"body": json.dumps(invalid_body)}
            response = qigua_handler(event, None)
            
            if response["statusCode"] == 400:
                error_count += 1
                print(f"✓ 错误处理测试{i+1}通过")
            else:
                print(f"✗ 错误处理测试{i+1}失败")
        
        success = error_count == len(invalid_requests)
        return {
            "success": success,
            "passed": error_count,
            "total": len(invalid_requests)
        }
    
    def test_all_question_types(self):
        """测试所有问题类型"""
        question_types = ["事业", "财运", "感情", "健康", "学业", "出行", "官司", "寻物", "通用"]
        success_count = 0
        
        for question_type in question_types:
            request_body = {
                "number1": 3,
                "number2": 5,
                "qigua_time": datetime.now().isoformat(),
                "question_type": question_type,
                "gender": "男"
            }
            
            event = {"body": json.dumps(request_body)}
            response = qigua_handler(event, None)
            
            if response["statusCode"] == 200:
                success_count += 1
                print(f"✓ {question_type}")
            else:
                print(f"✗ {question_type}")
        
        success = success_count == len(question_types)
        print(f"\n问题类型测试: {success_count}/{len(question_types)} 通过")
        
        return {
            "success": success,
            "passed": success_count,
            "total": len(question_types),
            "types": question_types
        }
    
    def test_performance(self):
        """性能测试"""
        batch_size = 10
        start_time = time.time()
        success_count = 0
        
        print(f"执行 {batch_size} 次请求...")
        
        for i in range(batch_size):
            request_body = {
                "number1": (i % 6) + 1,
                "number2": ((i + 1) % 6) + 1,
                "qigua_time": datetime.now().isoformat(),
                "question_type": "通用"
            }
            
            event = {"body": json.dumps(request_body)}
            response = qigua_handler(event, None)
            
            if response["statusCode"] == 200:
                success_count += 1
        
        end_time = time.time()
        total_time = end_time - start_time
        avg_time = total_time / batch_size
        
        print(f"✓ 性能测试完成:")
        print(f"  成功: {success_count}/{batch_size}")
        print(f"  总耗时: {total_time:.2f}秒")
        print(f"  平均: {avg_time*1000:.1f}毫秒/请求")
        
        return {
            "success": success_count == batch_size and avg_time < 1.0,
            "total_requests": batch_size,
            "successful_requests": success_count,
            "total_time": round(total_time, 3),
            "avg_time_ms": round(avg_time * 1000, 1)
        }
    
    def run_demo(self):
        """运行演示"""
        print("🌟 小六壬占卜演示")
        
        scenarios = [
            {"nums": (1, 6), "type": "事业", "desc": "工作升职", "gender": "男"},
            {"nums": (2, 4), "type": "财运", "desc": "投资理财", "gender": "女"},
            {"nums": (3, 5), "type": "感情", "desc": "恋爱关系", "gender": "女"},
        ]
        
        for i, scenario in enumerate(scenarios, 1):
            print(f"\n场景{i}: {scenario['desc']}")
            
            request_body = {
                "number1": scenario["nums"][0],
                "number2": scenario["nums"][1],
                "qigua_time": datetime.now().isoformat(),
                "question_type": scenario["type"],
                "gender": scenario["gender"]
            }
            
            event = {"body": json.dumps(request_body)}
            response = qigua_handler(event, None)
            
            if response["statusCode"] == 200:
                data = json.loads(response["body"])
                paipan = data["data"]["paipan_result"]
                luogong = paipan["paipan_data"]["liugong"]["luogong_position"]
                gong_name = paipan["paipan_data"]["liugong"][f"gong_{luogong}"]["name"]
                
                print(f"  报数: {scenario['nums']} → 落宫: {gong_name}")
                
                # 解卦
                jiegua_request = {
                    "paipan_result": paipan,
                    "question_type": scenario["type"],
                    "gender": scenario["gender"]
                }
                
                event = {"body": json.dumps(jiegua_request)}
                jiegua_response = jiegua_handler(event, None)
                
                if jiegua_response["statusCode"] == 200:
                    jiegua_data = json.loads(jiegua_response["body"])
                    interpretation = jiegua_data["data"]["interpretation_result"]
                    print(f"  解读: {interpretation['comprehensive_interpretation'][:80]}...")
    
    def quick_test(self):
        """快速测试"""
        print("🚀 快速测试模式")
        self.start_time = time.time()
        
        # 运行核心测试
        tests = [
            ("起卦API", self.test_qigua_api),
            ("解卦API", self.test_jiegua_api),
            ("寻物API", self.test_find_object_api),
            ("错误处理", self.test_error_handling)
        ]
        
        for test_name, test_func in tests:
            self.run_test(test_name, test_func)
        
        self.end_time = time.time()
        self.generate_report()
        self.print_summary()
    
    def full_test(self):
        """完整测试"""
        print("🚀 完整测试模式")
        self.start_time = time.time()
        
        # 运行所有测试
        tests = [
            ("起卦API", self.test_qigua_api),
            ("解卦API", self.test_jiegua_api),
            ("寻物API", self.test_find_object_api),
            ("错误处理", self.test_error_handling),
            ("问题类型", self.test_all_question_types),
            ("性能测试", self.test_performance)
        ]
        
        for test_name, test_func in tests:
            self.run_test(test_name, test_func)
        
        self.end_time = time.time()
        self.generate_report()
        self.print_summary()
    
    def generate_report(self):
        """生成测试报告"""
        total_tests = len(self.test_results)
        passed_tests = sum(1 for r in self.test_results.values() if r["status"] == "PASS")
        total_time = self.end_time - self.start_time if self.end_time and self.start_time else 0
        
        report_content = f"""# 小六壬占卜系统 - 测试报告

## 📊 测试概况

| 项目 | 值 |
|------|-----|
| **测试时间** | `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}` |
| **测试结果** | **{passed_tests}/{total_tests}** 通过 |
| **通过率** | **{passed_tests/total_tests*100:.1f}%** |
| **总耗时** | `{total_time:.3f}秒` |

---

## 🧪 测试结果详情

"""
        
        for test_name, result in self.test_results.items():
            status_icon = {"PASS": "✅", "FAIL": "❌", "ERROR": "💥"}[result["status"]]
            
            # 主标题
            report_content += f"### {status_icon} {test_name}\n\n"
            
            # 基础信息表格
            report_content += f"| 项目 | 值 |\n|------|-----|\n"
            report_content += f"| **状态** | `{result['status']}` |\n"
            report_content += f"| **耗时** | `{result['duration']}秒` |\n"
            report_content += f"| **时间** | `{result['timestamp']}` |\n"
            
            # 详细信息
            if result["status"] == "PASS" and "details" in result:
                details = result["details"]
                if isinstance(details, dict):
                    report_content += "\n**📋 测试详情**:\n\n"
                    for key, value in details.items():
                        if key == "success":
                            continue
                        elif key == "paipan_result":
                            # 简化排盘结果显示
                            if isinstance(value, dict) and "paipan_data" in value:
                                luogong_pos = value["paipan_data"]["liugong"]["luogong_position"]
                                gong_name = value["paipan_data"]["liugong"][f"gong_{luogong_pos}"]["name"]
                                report_content += f"- 🎯 **落宫**: `{luogong_pos}` - **{gong_name}**\n"
                        elif key == "interpretation":
                            # 截断过长的解读
                            text = str(value)
                            if len(text) > 120:
                                truncated = text[:120] + "..."
                                report_content += f"- 📖 **解读**: {truncated}\n"
                            else:
                                report_content += f"- 📖 **解读**: {text}\n"
                        elif key == "types":
                            # 格式化类型列表
                            if isinstance(value, list):
                                types_badges = " | ".join([f"`{t}`" for t in value])
                                report_content += f"- 🏷️ **支持类型**: {types_badges}\n"
                        elif key == "direction":
                            report_content += f"- 🧭 **方位**: **{value}**\n"
                        elif key == "probability":
                            percentage = f"{float(value)*100:.0f}%"
                            report_content += f"- 📊 **成功率**: **{percentage}**\n"
                        elif key == "yongshen":
                            if isinstance(value, list):
                                yongshen_str = " | ".join([f"`{y}`" for y in value])
                                report_content += f"- ⚡ **用神**: {yongshen_str}\n"
                        elif key == "request":
                            # 显示请求参数
                            if isinstance(value, dict):
                                report_content += f"\n**📥 请求参数**:\n```json\n{json.dumps(value, ensure_ascii=False, indent=2)}\n```\n"
                        elif key == "response":
                            # 显示响应结果
                            if isinstance(value, dict):
                                report_content += f"\n**📤 响应结果**:\n```json\n{json.dumps(value, ensure_ascii=False, indent=2)}\n```\n"
                        elif key in ["passed", "total"]:
                            # 统一处理通过率
                            continue
                        else:
                            report_content += f"- 📌 **{key}**: `{value}`\n"
                    
                    # 处理通过率信息
                    if "passed" in details and "total" in details:
                        passed = details["passed"]
                        total = details["total"]
                        success_rate = f"{passed}/{total}"
                        if total > 0:
                            percentage = f" ({passed/total*100:.0f}%)"
                            success_rate += percentage
                        report_content += f"- 🎯 **通过率**: **{success_rate}**\n"
            
            if "error" in result:
                report_content += f"\n❌ **错误信息**: `{result['error']}`\n"
            
            report_content += "\n---\n\n"
        
        # 系统信息
        project_root = os.getcwd()
        report_content += f"""## 🔧 系统环境

| 项目 | 信息 |
|------|------|
| **Python版本** | `{sys.version.split()[0]}` |
| **平台** | `{sys.platform}` |
| **项目路径** | `{project_root}` |
| **测试脚本** | `{os.path.basename(__file__)}` |

---

## 📋 API性能概览

| API端点 | 状态 | 响应时间 | 备注 |
|---------|------|----------|------|"""
        
        # API测试结果表格
        api_tests = ["起卦API", "解卦API", "寻物API"]
        for test_name in api_tests:
            if test_name in self.test_results:
                result = self.test_results[test_name]
                status_icon = "✅" if result["status"] == "PASS" else "❌"
                duration = result["duration"]
                note = "正常" if result["status"] == "PASS" else "异常"
                report_content += f"\n| {test_name} | {status_icon} `{result['status']}` | `{duration}s` | {note} |"
        
        # 测试总结
        failed_tests = total_tests - passed_tests
        if passed_tests == total_tests:
            summary_icon = "🎉"
            summary_text = "所有测试通过，系统运行良好！"
            summary_color = "🟢"
        else:
            summary_icon = "⚠️"
            summary_text = f"发现 {failed_tests} 个问题，需要检查。"
            summary_color = "🔴"
        
        report_content += f"""

---

## 📊 测试总结

{summary_icon} **{summary_text}**

| 统计项 | 数值 | 状态 |
|--------|------|------|
| **总测试项** | `{total_tests}` | - |
| **通过项目** | `{passed_tests}` | {summary_color} |
| **失败项目** | `{failed_tests}` | {"🟢" if failed_tests == 0 else "🔴"} |
| **整体通过率** | **{passed_tests/total_tests*100:.1f}%** | {summary_color} |
| **总执行时间** | `{total_time:.3f}秒` | 🟢 |

---

> **报告生成时间**: `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`  
> **系统状态**: {"🟢 健康" if passed_tests == total_tests else "🔴 需要关注"}
"""
        
        # 保存报告
        with open(self.report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        print(f"\n📄 测试报告已生成: {self.report_path}")
    
    def print_summary(self):
        """打印测试总结"""
        total_tests = len(self.test_results)
        passed_tests = sum(1 for r in self.test_results.values() if r["status"] == "PASS")
        
        print(f"\n{'='*60}")
        print(f"📊 测试总结")
        print(f"{'='*60}")
        print(f"总测试数: {total_tests}")
        print(f"通过测试: {passed_tests}")
        print(f"失败测试: {total_tests - passed_tests}")
        print(f"通过率: {passed_tests/total_tests*100:.1f}%")
        
        if passed_tests == total_tests:
            print("🎉 所有测试通过! API运行正常 ✨")
        else:
            print(f"⚠️ 有 {total_tests - passed_tests} 个测试失败")
            
            print("\n失败的测试:")
            for test_name, result in self.test_results.items():
                if result["status"] != "PASS":
                    print(f"  ❌ {test_name}: {result.get('error', 'Unknown error')}")


def main():
    """主函数"""
    runner = TestRunner()
    
    command = sys.argv[1] if len(sys.argv) > 1 else "quick"
    
    try:
        if command == "quick":
            runner.quick_test()
        elif command == "full":
            runner.full_test()
        elif command == "demo":
            runner.run_demo()
        elif command == "report":
            # 运行快速测试然后生成报告
            runner.quick_test()
        else:
            print(f"""
使用方法: python tests/test_runner.py [选项]

选项:
  quick    - 快速测试 (默认)
  full     - 完整测试
  demo     - 运行演示
  report   - 生成测试报告

示例:
  python tests/test_runner.py quick
  python tests/test_runner.py full
            """)
            return
            
        # 检查测试结果
        if hasattr(runner, 'test_results'):
            total_tests = len(runner.test_results)
            passed_tests = sum(1 for r in runner.test_results.values() if r["status"] == "PASS")
            success = passed_tests == total_tests
            sys.exit(0 if success else 1)
            
    except KeyboardInterrupt:
        print("\n\n用户中断测试")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 测试过程中出现错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()