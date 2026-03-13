package com.s204.login.ui;

import com.s204.login.bridge.PythonBridge;

import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JComboBox;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JTextField;
import java.awt.BorderLayout;
import java.awt.Color;
import java.awt.Font;
import java.awt.GridLayout;
import java.awt.event.WindowAdapter;
import java.awt.event.WindowEvent;
import java.io.File;
import java.util.ArrayList;
import java.util.List;

public class Pc2LoginFrame extends JFrame {

    private static class UserOption {
        final String id;
        final String usuario;
        final String nombre;

        UserOption(String id, String usuario, String nombre) {
            this.id = id;
            this.usuario = usuario;
            this.nombre = nombre;
        }

        @Override
        public String toString() {
            return id + " - " + nombre + " (" + usuario + ")";
        }
    }

    private final PythonBridge bridge;
    private final CameraPanel cameraPanel;

    private final JComboBox<UserOption> comboUsuarios;
    private final JLabel lblSesion;
    private final JLabel lblResultado;
    private final JLabel lblDetalle;

    private final JTextField txtUsuarioManual;
    private final JTextField txtContrasenaManual;

    private final List<UserOption> usuarios = new ArrayList<>();
    private String idSesionObjetivo = "";
    private String usuarioSesion = "";

    public Pc2LoginFrame(PythonBridge bridge) {
        this.bridge = bridge;

        setTitle("PC2 Control de Acceso");
        setSize(1100, 640);
        setLocationRelativeTo(null);
        setDefaultCloseOperation(JFrame.DISPOSE_ON_CLOSE);

        cameraPanel = new CameraPanel();
        comboUsuarios = new JComboBox<>();
        lblSesion = new JLabel("Sesion objetivo: no definida");
        lblResultado = new JLabel("Esperando...", JLabel.CENTER);
        lblDetalle = new JLabel("", JLabel.CENTER);
        txtUsuarioManual = new JTextField();
        txtContrasenaManual = new JTextField();

        construirUI();
        cameraPanel.iniciar();
        cargarUsuarios();

        addWindowListener(new WindowAdapter() {
            @Override
            public void windowClosing(WindowEvent e) {
                cameraPanel.detener();
            }
        });
    }

    private void construirUI() {
        JPanel root = new JPanel(new BorderLayout(10, 10));
        Theme.styleRootPanel(root);
        root.setBorder(BorderFactory.createEmptyBorder(10, 10, 10, 10));

        root.add(cameraPanel, BorderLayout.WEST);

        JPanel right = new JPanel(new GridLayout(0, 1, 8, 8));
        right.setBackground(Theme.BG_MAIN);
        right.setBorder(BorderFactory.createEmptyBorder(10, 10, 10, 10));

        JPanel pSesion = new JPanel(new GridLayout(0, 1, 6, 6));
        Theme.stylePanel(pSesion);
        Theme.styleTitleBorder(pSesion, "Sesion");
        pSesion.add(Theme.label("Usuario objetivo"));
        Theme.styleCombo(comboUsuarios);
        pSesion.add(comboUsuarios);

        JButton btnGuardarSesion = new JButton("Guardar sesion objetivo");
        btnGuardarSesion.addActionListener(_e -> guardarSesion());
        Theme.styleButton(btnGuardarSesion, Theme.ACCENT_BLUE);

        JButton btnActualizar = new JButton("Actualizar usuarios");
        btnActualizar.addActionListener(_e -> cargarUsuarios());
        Theme.styleButton(btnActualizar, Theme.ACCENT_ORANGE);

        pSesion.add(btnGuardarSesion);
        pSesion.add(btnActualizar);
        Theme.styleMutedLabel(lblSesion);
        pSesion.add(lblSesion);

        JPanel pResultado = new JPanel(new GridLayout(0, 1, 6, 6));
        Theme.stylePanel(pResultado);
        Theme.styleTitleBorder(pResultado, "Resultado");
        lblResultado.setFont(new Font("Arial", Font.BOLD, 24));
        lblResultado.setForeground(Theme.FG_PRIMARY);
        lblDetalle.setForeground(Theme.FG_SECONDARY);
        pResultado.add(lblResultado);
        pResultado.add(lblDetalle);

        JButton btnRostro = new JButton("Validar acceso con rostro");
        btnRostro.addActionListener(_e -> validarConRostro());
        Theme.styleButton(btnRostro, Theme.ACCENT_GREEN);
        pResultado.add(btnRostro);

        JPanel pManual = new JPanel(new GridLayout(0, 1, 6, 6));
        Theme.stylePanel(pManual);
        Theme.styleTitleBorder(pManual, "Login manual");
        pManual.add(Theme.label("Usuario"));
        Theme.styleInput(txtUsuarioManual);
        pManual.add(txtUsuarioManual);
        pManual.add(Theme.label("Contrasena"));
        Theme.styleInput(txtContrasenaManual);
        pManual.add(txtContrasenaManual);

        JButton btnManual = new JButton("Entrar con credenciales");
        btnManual.addActionListener(_e -> loginManual());
        Theme.styleButton(btnManual, Theme.ACCENT_BLUE);
        pManual.add(btnManual);

        right.add(pSesion);
        right.add(pResultado);
        right.add(pManual);

        root.add(right, BorderLayout.CENTER);
        setContentPane(root);
    }

    private void cargarUsuarios() {
        comboUsuarios.removeAllItems();
        usuarios.clear();
        idSesionObjetivo = "";
        usuarioSesion = "";
        lblSesion.setForeground(Theme.FG_SECONDARY);
        lblSesion.setText("Sesion objetivo: no definida");

        PythonBridge.CmdResult r = bridge.ejecutar("list_users");
        if (!r.ok()) {
            JOptionPane.showMessageDialog(this,
                    "No se pudieron cargar usuarios.\n" + r.error(),
                    "Usuarios",
                    JOptionPane.ERROR_MESSAGE);
            return;
        }

        for (String line : r.lines()) {
            String[] p = line.split("\\|", -1);
            if (p.length >= 4 && !p[0].isBlank()) {
                String id = p[0];
                String usuario = p[1];
                String nombre = p[2] + " " + p[3];
                UserOption opt = new UserOption(id, usuario, nombre);
                usuarios.add(opt);
                comboUsuarios.addItem(opt);
            }
        }

        if (usuarios.isEmpty()) {
            JOptionPane.showMessageDialog(this,
                    "No hay usuarios registrados en la base de datos.",
                    "Usuarios",
                    JOptionPane.INFORMATION_MESSAGE);
        }
    }

    private void guardarSesion() {
        UserOption sel = (UserOption) comboUsuarios.getSelectedItem();
        if (sel == null) {
            JOptionPane.showMessageDialog(this, "No hay usuario seleccionado", "Sesion", JOptionPane.WARNING_MESSAGE);
            return;
        }

        idSesionObjetivo = sel.id;
        usuarioSesion = sel.usuario;
        lblSesion.setForeground(Theme.ACCENT_GREEN);
        lblSesion.setText("Sesion objetivo: " + sel.toString());
    }

    private void validarConRostro() {
        if (idSesionObjetivo.isBlank()) {
            JOptionPane.showMessageDialog(this, "Primero guarda una sesion objetivo", "Sesion", JOptionPane.WARNING_MESSAGE);
            return;
        }

        try {
            File foto = cameraPanel.guardarSnapshotTemporal();
            PythonBridge.CmdResult r = bridge.ejecutar("identify_face", foto.getAbsolutePath(), idSesionObjetivo);
            foto.delete();

            if (!r.ok() || r.lines().isEmpty()) {
                setResultado(false, "Error", r.error() == null ? "No hubo respuesta" : r.error());
                return;
            }

            String[] p = r.lines().get(0).split("\\|", -1);
            if (p.length < 5) {
                setResultado(false, "Error", "Respuesta invalida de reconocimiento");
                return;
            }

            String estado = p[1];
            String nombreDetectado = p[2];
            String usuarioDetectado = p[3];
            String idDetectado = p[4];

            if ("acceso_correcto".equals(estado)) {
                setResultado(true,
                        "ACCESO CORRECTO",
                        "Usuario detectado: " + nombreDetectado + " (" + usuarioDetectado + ") ID: " + idDetectado);
            } else {
                setResultado(false,
                        "ACCESO DENEGADO",
                        "Intento detectado: " + nombreDetectado + " (" + usuarioDetectado + ") ID: " + idDetectado);
            }
        } catch (Exception ex) {
            setResultado(false, "Error", ex.getMessage());
        }
    }

    private void loginManual() {
        String usuario = txtUsuarioManual.getText().trim();
        String contrasena = txtContrasenaManual.getText().trim();
        if (usuario.isBlank() || contrasena.isBlank()) {
            JOptionPane.showMessageDialog(this, "Captura usuario y contrasena", "Login manual", JOptionPane.WARNING_MESSAGE);
            return;
        }

        PythonBridge.CmdResult r = bridge.ejecutar("verify_manual", usuario, contrasena);
        if (!r.ok() || r.lines().isEmpty()) {
            setResultado(false, "ACCESO DENEGADO", "Intento manual: " + usuario);
            return;
        }

        String[] p = r.lines().get(0).split("\\|", -1);
        if (p.length < 4) {
            setResultado(false, "Error", "Respuesta invalida de login manual");
            return;
        }

        setResultado(true, "ACCESO CORRECTO", "Bienvenido: " + p[2] + " (" + p[3] + ")");
    }

    private void setResultado(boolean exito, String titulo, String detalle) {
        if (exito) {
            lblResultado.setForeground(Theme.ACCENT_GREEN);
            lblDetalle.setForeground(Theme.FG_PRIMARY);
        } else {
            lblResultado.setForeground(Theme.ACCENT_RED);
            lblDetalle.setForeground(Theme.FG_PRIMARY);
        }
        lblResultado.setText(titulo);
        lblDetalle.setText(detalle);
    }
}
