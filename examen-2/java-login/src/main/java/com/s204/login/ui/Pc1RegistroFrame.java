package com.s204.login.ui;

import com.s204.login.bridge.PythonBridge;

import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JTextField;
import java.awt.BorderLayout;
import java.awt.Color;
import java.awt.GridLayout;
import java.awt.event.WindowAdapter;
import java.awt.event.WindowEvent;
import java.io.File;

public class Pc1RegistroFrame extends JFrame {

    private final PythonBridge bridge;
    private final CameraPanel cameraPanel;

    private final JTextField txtNombre;
    private final JTextField txtApellido;
    private final JTextField txtUsuario;
    private final JTextField txtContrasena;
    private final JLabel lblEstado;

    public Pc1RegistroFrame(PythonBridge bridge) {
        this.bridge = bridge;

        setTitle("PC1 Registro de Usuario");
        setSize(980, 600);
        setLocationRelativeTo(null);
        setDefaultCloseOperation(JFrame.DISPOSE_ON_CLOSE);

        cameraPanel = new CameraPanel();
        txtNombre = new JTextField();
        txtApellido = new JTextField();
        txtUsuario = new JTextField();
        txtContrasena = new JTextField();
        lblEstado = new JLabel("Listo", JLabel.CENTER);

        construirUI();
        cameraPanel.iniciar();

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

        JPanel form = new JPanel(new GridLayout(0, 1, 8, 8));
        Theme.stylePanel(form);

        form.add(Theme.label("Nombre"));
        Theme.styleInput(txtNombre);
        form.add(txtNombre);
        form.add(Theme.label("Apellido"));
        Theme.styleInput(txtApellido);
        form.add(txtApellido);
        form.add(Theme.label("Usuario"));
        Theme.styleInput(txtUsuario);
        form.add(txtUsuario);
        form.add(Theme.label("Contrasena"));
        Theme.styleInput(txtContrasena);
        form.add(txtContrasena);

        JButton btnRegistrar = new JButton("Capturar y Registrar");
        btnRegistrar.addActionListener(_e -> registrar());
        Theme.styleButton(btnRegistrar, Theme.ACCENT_BLUE);

        lblEstado.setForeground(Theme.FG_SECONDARY);
        form.add(btnRegistrar);
        form.add(lblEstado);

        root.add(form, BorderLayout.CENTER);
        setContentPane(root);
    }

    private void registrar() {
        String nombre = txtNombre.getText().trim();
        String apellido = txtApellido.getText().trim();
        String usuario = txtUsuario.getText().trim();
        String contrasena = txtContrasena.getText().trim();

        if (nombre.isEmpty() || apellido.isEmpty() || usuario.isEmpty() || contrasena.isEmpty()) {
            lblEstado.setForeground(Theme.ACCENT_ORANGE);
            lblEstado.setText("Completa todos los campos");
            return;
        }

        try {
            File foto = cameraPanel.guardarSnapshotTemporal();
            PythonBridge.CmdResult r = bridge.ejecutar(
                    "register",
                    nombre,
                    apellido,
                    usuario,
                    contrasena,
                    foto.getAbsolutePath()
            );
            foto.delete();

            if (!r.ok()) {
                lblEstado.setForeground(Theme.ACCENT_RED);
                lblEstado.setText("Error: " + r.error());
                JOptionPane.showMessageDialog(this, r.error(), "Registro", JOptionPane.ERROR_MESSAGE);
                return;
            }

            lblEstado.setForeground(Theme.ACCENT_GREEN);
            lblEstado.setText("Usuario registrado: " + usuario);
            JOptionPane.showMessageDialog(this, "Registro correcto de " + usuario, "Registro", JOptionPane.INFORMATION_MESSAGE);
            txtNombre.setText("");
            txtApellido.setText("");
            txtUsuario.setText("");
            txtContrasena.setText("");
        } catch (Exception ex) {
            lblEstado.setForeground(Theme.ACCENT_RED);
            lblEstado.setText("Error: " + ex.getMessage());
            JOptionPane.showMessageDialog(this, ex.getMessage(), "Registro", JOptionPane.ERROR_MESSAGE);
        }
    }
}
