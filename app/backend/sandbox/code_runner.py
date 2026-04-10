from e2b_code_interpreter import Sandbox

SANDBOX_DATA_PATH = "/home/user/data.csv"


class CodeRunner:
    """
    Executes pandas code safely inside an E2B sandbox.

    Each run spins up a fresh isolated container, uploads the data file,
    executes the code, and destroys the container — your server is never
    exposed to arbitrary code execution.

    Usage:
        runner = CodeRunner()
        result = runner.run(code='print(df.head())', file_path='sales.csv')
        if result['success']:
            print(result['output'])
        else:
            print('Error:', result['output'])
    """

    def run(self, code: str, file_path: str) -> dict:
        """
        Execute code against a data file in an isolated E2B sandbox.

        Args:
            code: Python code string. Use pd.read_csv('data.csv') to
                  read the uploaded file — the path is rewritten automatically.
            file_path: Local path to the CSV or Excel file to upload.

        Returns:
            {
                'success': bool,
                'output': str,  # stdout on success, error message on failure
            }
        """
        sandboxed_code = code.replace(
            "pd.read_csv('data.csv')",
            f"pd.read_csv('{SANDBOX_DATA_PATH}')",
        ).replace(
            'pd.read_csv("data.csv")',
            f'pd.read_csv("{SANDBOX_DATA_PATH}")',
        )

        sandbox = Sandbox.create()
        try:
            with open(file_path, "rb") as f:
                sandbox.files.write(SANDBOX_DATA_PATH, f)

            result = sandbox.run_code(sandboxed_code)
        finally:
            sandbox.kill()

        if result.error:
            return {
                "success": False,
                "output": f"{result.error.name}: {result.error.value}",
            }

        return {
            "success": True,
            "output": "\n".join(result.logs.stdout),
        }
