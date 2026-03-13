package com.s204.login.bridge;

import java.io.BufferedReader;
import java.io.File;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

public class PythonBridge {

    public record CmdResult(boolean ok, List<String> lines, String error) {}

    private final String pythonExe;
    private final String cliPath;

    public PythonBridge() {
        this.pythonExe = resolvePythonExe();
        this.cliPath = resolveCliPath();
    }

    private String resolvePythonExe() {
        String env = System.getenv("PYTHON_EXE");
        if (env != null && !env.isBlank()) {
            return env;
        }

        String[] candidatos = {
                "../Scripts/python.exe",
                "../../Scripts/python.exe",
                "Scripts/python.exe"
        };
        for (String c : candidatos) {
            if (new File(c).exists()) {
                return c;
            }
        }
        return "python";
    }

    private String resolveCliPath() {
        String env = System.getenv("API_CLI_PATH");
        if (env != null && !env.isBlank()) {
            return env;
        }

        String[] candidatos = {
                "../api_cli.py",
                "examen-2/api_cli.py",
                "api_cli.py"
        };

        for (String c : candidatos) {
            if (new File(c).exists()) {
                return c;
            }
        }
        return "../api_cli.py";
    }

    public CmdResult ejecutar(String... args) {
        try {
            List<String> cmd = new ArrayList<>();
            cmd.add(pythonExe);
            cmd.add(cliPath);
            for (String a : args) {
                cmd.add(a);
            }

            ProcessBuilder pb = new ProcessBuilder(cmd);
            pb.redirectErrorStream(true);

            Process p = pb.start();
            List<String> salida = new ArrayList<>();
            try (BufferedReader br = new BufferedReader(
                    new InputStreamReader(p.getInputStream(), StandardCharsets.UTF_8))) {
                String line;
                while ((line = br.readLine()) != null) {
                    if (!line.isBlank()) {
                        salida.add(line.trim());
                    }
                }
            }

            int exit = p.waitFor();
            if (exit != 0) {
                if (salida.isEmpty()) {
                    return new CmdResult(false, List.of(), "Error ejecutando Python");
                }
                String msg = salida.get(salida.size() - 1);
                return new CmdResult(false, salida, msg);
            }

            if (!salida.isEmpty() && salida.get(0).startsWith("ERR|")) {
                return new CmdResult(false, salida, salida.get(0).substring(4));
            }

            return new CmdResult(true, salida, null);
        } catch (IOException | InterruptedException ex) {
            return new CmdResult(false, List.of(), ex.getMessage());
        }
    }
}
