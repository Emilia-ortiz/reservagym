from app import app, db, Clase, Reserva, Usuario

with app.app_context():
    # 1. Obtenemos todas las clases configuradas
    todas_las_clases = Clase.query.all()
    
    print("\n" + "="*40)
    print("      ESTADO ACTUAL DEL GIMNASIO")
    print("="*40)

    for c in todas_las_clases:
        # 2. Buscamos manualmente las reservas para el ID de esta clase
        reservas_clase = Reserva.query.filter_by(clase_id=c.id).all()
        
        # 3. Obtenemos los nombres de usuario de esas reservas
        nombres = []
        for r in reservas_clase:
            u = Usuario.query.get(r.usuario_id)
            if u:
                nombres.append(u.username)
        
        # 4. Mostramos el resultado
        print(f"\n>> ACTIVIDAD: {c.nombre}")
        print(f"   Cupos ocupados: {len(nombres)} de {c.cupo_maximo}")
        print(f"   Inscritos: {', '.join(nombres) if nombres else 'Sin reservas'}")
    
    print("\n" + "="*40)