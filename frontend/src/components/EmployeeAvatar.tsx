import type { OfficeEmployee } from '../data/employees'

interface EmployeeAvatarProps {
  employee: OfficeEmployee
}

export function EmployeeAvatar({ employee }: EmployeeAvatarProps) {
  return (
    <group position={[0, 0, 0.6]}>
      <mesh position={[0, 0.9, 0]} castShadow>
        <capsuleGeometry args={[0.27, 0.5, 5, 10]} />
        <meshStandardMaterial color={employee.color} roughness={0.72} />
      </mesh>
      <mesh position={[0, 1.65, 0]} castShadow>
        <sphereGeometry args={[0.25, 20, 16]} />
        <meshStandardMaterial color="#d9b49a" roughness={0.82} />
      </mesh>
      <mesh position={[0, 1.79, -0.015]} castShadow>
        <sphereGeometry args={[0.255, 20, 10, 0, Math.PI * 2, 0, Math.PI * 0.58]} />
        <meshStandardMaterial color="#283443" roughness={0.9} />
      </mesh>
      <mesh position={[-0.095, 1.66, 0.22]}>
        <sphereGeometry args={[0.018, 8, 8]} />
        <meshBasicMaterial color="#15212d" />
      </mesh>
      <mesh position={[0.095, 1.66, 0.22]}>
        <sphereGeometry args={[0.018, 8, 8]} />
        <meshBasicMaterial color="#15212d" />
      </mesh>
    </group>
  )
}
