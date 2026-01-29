interface DigitalRepresentationProps {
  sessionId: string
}

const DigitalRepresentation = ({ sessionId }: DigitalRepresentationProps) => {
  return (
    <div className="card">
      <h2 className="card-title">Digital Representation</h2>
      {sessionId ? (
        <p>Visualizing digital twin for session: <strong>{sessionId}</strong></p>
      ) : (
        <p>No session available. Please upload a report first.</p>
      )}
    </div>
  )
}

export default DigitalRepresentation
