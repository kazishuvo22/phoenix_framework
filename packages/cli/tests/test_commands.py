"""Test CLI commands"""
import subprocess

def test_cli_help():
    """Test CLI help command"""
    result = subprocess.run(
        ["job-server", "--help"],
        capture_output=True,
        text=True
    )
    assert result.returncode == 0
    assert "worker" in result.stdout
    print("✅ CLI tests passed")

if __name__ == "__main__":
    test_cli_help()